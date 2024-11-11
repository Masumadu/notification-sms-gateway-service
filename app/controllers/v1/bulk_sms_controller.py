import json
import uuid
from typing import List

import requests
from amqp import exceptions as amqp_exc
from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from kombu import exceptions as kombu_exc

from app.constants import (
    BULK_SMS_TRACKER,
    DELIVERY_TRACKER,
    SMS_BATCH_SIZE,
    OdooSmsStatusEnum,
    SmsTypeEnum,
)
from app.core.exceptions import AppException
from app.core.service_interfaces import SmsData
from app.models import BulkSmsModel, SmsContactModel
from app.repositories import BulkSmsRepository, SmsDeliveryReportRepository
from app.services import RedisService
from app.utils import (
    cache_delivery_record,
    cache_sms_record,
    load_in_batches,
    profiler,
    remove_none_fields,
    validate_phone_number,
)
from config import settings

from .sms_sender_id_controller import SmsSenderIdController
from .sms_template_controller import SmsTemplateController


class BulkSmsController:
    def __init__(
        self,
        bulk_sms_repository: BulkSmsRepository,
        sms_delivery_report_repository: SmsDeliveryReportRepository,
        sms_template_controller: SmsTemplateController,
        sms_sender_id_controller: SmsSenderIdController,
        redis_service: RedisService,
    ):
        self.bulk_sms_repository = bulk_sms_repository
        self.sms_delivery_report_repository = sms_delivery_report_repository
        self.sms_template_controller = sms_template_controller
        self.sms_sender_id_controller = sms_sender_id_controller
        self.redis_service = redis_service

    @profiler()
    def send_bulk_sms(self, auth_user: dict, obj_data: dict) -> dict:
        user_id = auth_user.get("id")
        try:
            self.sms_sender_id_controller.validate_sender_id(
                filter_param={"user_id": user_id, "sender": obj_data.get("sender")}
            )
            sms_id = str(self.create_sms_record(user_id=user_id, obj_data=obj_data).id)
        except AppException.BadRequestException:
            sms_id = cache_sms_record(
                id_=str(uuid.uuid4()),
                user_id=user_id,
                data=obj_data,
                redis_instance=self.redis_service,
            )
        else:
            self.save_sms_record()
        self.create_task(obj_data=obj_data, sms_id=sms_id, user_id=user_id)
        return {"id": sms_id, "is_success": True}

    def get_all_bulk_sms(
        self, auth_user: dict, page_params: Params, query_params: dict
    ) -> paginate:
        return self.bulk_sms_repository.advance_query(
            keyword=query_params.get("keyword"),
            date_filter={
                "date": query_params.get("date"),
                "min_date": query_params.get("min_date"),
                "max_date": query_params.get("max_date"),
                "column": query_params.get("date_column"),
            },
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            filter_params=remove_none_fields({"user_id": auth_user.get("id")}),
            paginate_data=True,
            page_params=page_params,
        )

    def get_bulk_sms(self, obj_id: str) -> BulkSmsModel:
        return self.bulk_sms_repository.find_by_id(obj_id=obj_id)

    def send_bulk_sms_with_template(self, auth_user: dict, obj_data: dict):
        user_id = auth_user.get("id")
        template = self.sms_template_controller.generate_message(
            query_template={
                "id": obj_data.get("template_id"),
                "user_id": user_id,
                "name": obj_data.get("template_name"),
            },
            keywords=obj_data.get("keywords"),
        )
        sender = obj_data.get("sender")
        filter_ = {"sender": sender} if sender else {"id": template.get("sender_id")}
        obj_data["sender"] = self.sms_sender_id_controller.validate_sender_id(
            filter_param={"user_id": user_id, **filter_}
        ).sender
        obj_data["message"] = template.get("redacted_message")
        obj_data["tags"] = obj_data.get("tags") or template.get("tags")
        bulk_sms: BulkSmsModel = self.create_sms_record(
            user_id=user_id, obj_data=obj_data
        )
        obj_data["message"] = template.get("message")
        self.create_task(obj_data=obj_data, sms_id=str(bulk_sms.id), user_id=user_id)
        return {"id": bulk_sms.id, "is_success": True}

    def send_bulk_sms_to_odoo_recipients(self, auth_user: dict, obj_data: dict) -> dict:
        user_id = auth_user.get("id")
        obj_data["recipients"], invalid_numbers = self.validate_odoo_recipients(
            obj_data.get("recipients")
        )
        webhook_url = obj_data.get("webhook_url")
        try:
            if invalid_numbers:
                requests.post(
                    url=webhook_url,
                    json={
                        "sms_status": OdooSmsStatusEnum.wrong_number_format.value,
                        "uuids": invalid_numbers,
                    },
                )
            self.sms_sender_id_controller.validate_sender_id(
                filter_param={"user_id": user_id, "sender": obj_data.get("sender")}
            )
            sms_id = str(self.create_sms_record(user_id=user_id, obj_data=obj_data).id)
        except requests.exceptions.RequestException as exc:
            raise AppException.InternalServerException(
                error_message=f"error calling url {webhook_url, exc}"
            )
        except AppException.BadRequestException:
            sms_id = cache_sms_record(
                id_=str(uuid.uuid4()),
                user_id=user_id,
                data=obj_data,
                redis_instance=self.redis_service,
            )
        else:
            self.save_sms_record()
        self.create_task(
            obj_data={
                "sender": obj_data.get("sender"),
                "recipients": obj_data.get("recipients"),
                "message": obj_data.get("message"),
                "type": obj_data.get("type"),
                "webhook_url": webhook_url,
            },
            sms_id=sms_id,
            user_id=user_id,
        )
        return {"id": sms_id, "is_success": True}

    # noinspection PyMethodMayBeStatic
    def validate_odoo_recipients(self, recipients):
        valid_recipients, invalid_numbers, duplicates = [], [], []
        for data in load_in_batches(recipients, 200):
            for recipient in data:
                number = recipient.get("number")
                id_ = recipient.get("uuid")
                try:
                    if number not in duplicates:
                        recipient["number"] = validate_phone_number(number)
                        valid_recipients.append(recipient)
                        duplicates.append(number)
                except AppException.ValidationException:
                    invalid_numbers.append(id_)
        return valid_recipients, invalid_numbers

    # noinspection PyMethodMayBeStatic
    def get_recipients(self, groups: List[uuid.UUID]):
        members: List[SmsContactModel] = SmsContactModel.get_group_members(
            group_ids=groups
        )
        return [member.phone for member in members]

    def create_sms_record(self, user_id: str, obj_data: dict):
        return self.bulk_sms_repository.create(
            obj_in={
                "user_id": user_id,
                "sender": obj_data.get("sender"),
                "message": obj_data.get("message"),
                "type": obj_data.get("type"),
                "tags": obj_data.get("tags"),
            }
        )

    def create_delivery_record(self, user_id: str, sms_id: str, recipients: list):
        return self.sms_delivery_report_repository.create(
            obj_in={
                "sms_id": sms_id,
                "sms_type": SmsTypeEnum.bulk,
                "total_recipients": len(recipients),
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    # noinspection PyMethodMayBeStatic
    def create_task(self, obj_data: dict, sms_id: str, user_id: str):
        from app.tasks import high_priority_sms

        bulk_recipients = obj_data.get("recipients")
        for batch in load_in_batches(data=bulk_recipients, size=SMS_BATCH_SIZE):
            try:
                delivery_id = str(
                    self.create_delivery_record(
                        user_id=user_id, sms_id=sms_id, recipients=batch
                    ).id
                )
            except AppException.BadRequestException:
                delivery_id = cache_delivery_record(
                    id_=str(uuid.uuid4()),
                    user_id=user_id,
                    data={
                        "sms_id": sms_id,
                        "sms_type": SmsTypeEnum.bulk.value,
                        "total_recipients": SMS_BATCH_SIZE,
                    },
                    redis_instance=self.redis_service,
                )
            else:
                self.save_delivery_record()
            try:
                high_priority_sms.apply_async(
                    kwargs={
                        "sms_data": SmsData(
                            sender=obj_data.get("sender"),
                            recipients=batch,
                            message=obj_data.get("message"),
                            type_=obj_data.get("type"),
                            webhook_url=obj_data.get("webhook_url"),
                        ),
                        "delivery_report_id": delivery_id,
                        "user_id": user_id,
                    },
                    kwargsrepr="",
                )
            except (kombu_exc.KombuError, amqp_exc.AMQPError) as exc:
                raise AppException.InternalServerException(
                    error_message=f"CeleryBrokerError({exc})",
                    context=f"CeleryBrokerError({exc})",
                )
        return None

    def save_sms_record(self):
        key = f"{settings.fastapi_config}_{BULK_SMS_TRACKER}"
        tracker: list = json.loads(self.redis_service.get(key) or "[]")
        total_records = 5 if len(tracker) > 5 else len(tracker)
        if tracker:
            for index in range(0, total_records):
                try:
                    self.bulk_sms_repository.create(
                        json.loads(self.redis_service.get(tracker[index]))
                    )
                    self.redis_service.set(key, json.dumps(tracker[index + 1 :]))
                    self.redis_service.delete(tracker[index])
                except AppException.BadRequestException:
                    break
        return None

    def save_delivery_record(self):
        key = f"{settings.fastapi_config}_{DELIVERY_TRACKER}"
        tracker: list = json.loads(self.redis_service.get(key) or "[]")
        total_records = 5 if len(tracker) > 5 else len(tracker)
        if tracker:
            for index in range(0, total_records):
                try:
                    self.sms_delivery_report_repository.create(
                        json.loads(self.redis_service.get(tracker[index]))
                    )
                    self.redis_service.set(key, json.dumps(tracker[index + 1 :]))
                except AppException.BadRequestException:
                    break
        return None
