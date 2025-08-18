import json
from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from quantum_notify_auth.constants import (
    KAFKA_RECOVERY_QUEUE,
    SMS_BATCH_SIZE,
    SMS_REQUEST_SIZE,
)
from quantum_notify_auth.exceptions import AppException, HTTPException
from quantum_notify_auth.utils import (
    generate_sms_limit_cache_key,
    load_in_batches,
    remove_duplicates,
    remove_none_fields,
)

from app.models import RecipientRequestModel
from app.producer import KafkaPublisher
from app.repositories import (
    RecipientRepository,
    SenderIdRepository,
    SmsBatchRepository,
    SmsRepository,
)
from app.schema.v1 import SenderIdSchema
from app.services import RedisService
from config import settings

from .sms_batch_controller import SmsBatchController


class SmsController:
    def __init__(
        self,
        sms_repository: SmsRepository,
        sms_batch_repository: SmsBatchRepository,
        recipient_repository: RecipientRepository,
        sender_id_repository: SenderIdRepository,
        sms_batch_controller: SmsBatchController,
        redis_service: RedisService,
    ):
        self.sms_repository = sms_repository
        self.sms_batch_repository = sms_batch_repository
        self.recipient_repository = recipient_repository
        self.sender_id_repository = sender_id_repository
        self.sms_batch_controller = sms_batch_controller
        self.redis_service = redis_service
        self.cache_key = "sms_{}_{}"

    def send_sms(self, auth_user: dict, obj_data: dict) -> dict:
        obj_data.update({"user_id": auth_user.get("id")})
        self.validate_sender(
            user_id=obj_data.get("user_id"), sender=obj_data.get("sender")
        )
        obj_data.update(
            {"recipients": remove_duplicates(data=obj_data.get("recipients"))}
        )
        self.validate_sms_limit(obj_data)
        sms = self.create_sms_record(obj_data=obj_data)
        obj_data.update(
            {"sms_id": str(sms.id), "priority": f"{obj_data.get('priority')}_priority"}
        )
        if sms.total_recipients > SMS_BATCH_SIZE:
            obj_data.update({"priority": "bulk"})
            self.bulk_request(obj_data=obj_data)
        else:
            self.sms_batch_controller.create_sms_batch(obj_data=obj_data)
        return {"id": sms.id, "is_success": True}

    def validate_sms_limit(self, obj_data: dict):
        sms_limit_cache_key = generate_sms_limit_cache_key(obj_data["user_id"])
        if success_sms_count := self.redis_service.get(sms_limit_cache_key):
            success_sms_count = int(success_sms_count)
            remaining_sms_quota = settings.max_sms_limit - success_sms_count
            current_month = datetime.now().strftime("%B")
            if (
                success_sms_count >= settings.max_sms_limit
                or len(obj_data["recipients"]) > remaining_sms_quota
            ):  # noqa
                raise AppException.BadRequestException(
                    error_message=f"SmsLimitError(month='{current_month}', max_limit={settings.max_sms_limit} total_sent={success_sms_count}, remaining={remaining_sms_quota})"  # noqa
                )
        return obj_data

    def send_odoo_sms(self, auth_user: dict, obj_data: dict) -> dict:
        recipients = obj_data.get("recipients")
        request_ids = [r.get("uuid") for r in recipients]
        processed_requests = set(
            RecipientRequestModel.get_processed_request(request_ids)
        )
        unprocessed_requests = [
            r for r in recipients if r.get("uuid") not in processed_requests
        ]
        if not unprocessed_requests:
            raise AppException.ResourceExistException(
                error_message=f"RequestAlreadyProcessed({recipients})"
            )
        obj_data.update({"recipients": unprocessed_requests, "odoo": True})
        return self.send_sms(auth_user, obj_data)

    def validate_sender(self, user_id: str, sender: str):
        try:
            sender_id = self.redis_service.get(
                self.cache_key.format(user_id, sender)
            ) or self.sender(sender, user_id)
        except HTTPException:
            sender_id = self.sender(sender, user_id)
        sender_id = json.loads(sender_id)
        if not sender_id.get("is_active"):
            raise AppException.BadRequestException(
                error_message=f"SenderError({sender}) not activated"
            )
        return sender_id

    # noinspection PyMethodMayBeStatic
    def sender(self, sender: str, user_id: str):
        sender_id = self.sender_id_repository.find(
            filter_param={"user_id": user_id, "sender": sender}
        )
        value = SenderIdSchema.model_validate(sender_id).model_dump_json()
        self.redis_service.set(name=self.cache_key.format(user_id, sender), value=value)
        return value

    def create_sms_record(self, obj_data: dict):
        return self.sms_repository.create(
            obj_in={
                "user_id": obj_data.get("user_id"),
                "sender": obj_data.get("sender"),
                "message": obj_data.get("message"),
                "priority": obj_data.get("priority"),
                "tags": obj_data.get("tags"),
                "total_recipients": len(obj_data.get("recipients")),
                "require_callback": bool(obj_data.get("webhook_url")),
                "created_by": obj_data.get("user_id"),
                "updated_by": obj_data.get("user_id"),
            }
        )

    def bulk_request(self, obj_data: dict):
        from app.tasks import send_to_recovery_queue

        recipients = obj_data.get("recipients")
        kafka_topic = f"{obj_data.get('priority')}_request".upper()
        for batch in load_in_batches(data=recipients, size=SMS_REQUEST_SIZE):
            message = {
                "data": {
                    "user_id": obj_data.get("user_id"),
                    "sms_id": obj_data.get("sms_id"),
                    "sender": obj_data.get("sender"),
                    "recipients": batch,
                    "message": obj_data.get("message"),
                    "priority": obj_data.get("priority"),
                    "webhook_url": obj_data.get("webhook_url"),
                    "odoo": bool(obj_data.get("odoo")),
                },
                "metadata": {"topic": kafka_topic},
            }
            try:
                KafkaPublisher.publish_to_kafka(kafka_topic, message)
                self.sms_repository.update_by_id(
                    obj_id=obj_data.get("sms_id"), obj_in={"status": "successful"}
                )
            except AppException.BadRequestException as exc:
                send_to_recovery_queue(data=message, queue=KAFKA_RECOVERY_QUEUE)
                self.sms_repository.update_by_id(
                    obj_id=obj_data.get("sms_id"),
                    obj_in={
                        "status": "failed",
                        "error": str(exc),
                        "comment": "sent_to_recovery_queue",
                    },
                )
        return None

    def get_all_sms(
        self, auth_user: dict, page_params: Params, query_params: dict
    ) -> paginate:
        return self.sms_repository.advance_query(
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

    def get_sms(self, obj_id: str):
        return self.sms_repository.find_by_id(obj_id=obj_id)

    def get_sms_batches(self, sms_id: str, page_params: Params) -> paginate:
        return self.sms_batch_repository.find_all(
            filter_param={"sms_id": sms_id}, paginate_data=True, page_params=page_params
        )

    def get_sms_recipients(self, sms_id: str, page_params: Params) -> paginate:
        batches = self.sms_batch_repository.find_all(filter_param={"sms_id": sms_id})
        return self.recipient_repository.advance_query(
            contains={"batch_id": [str(batch.id) for batch in batches]},
            paginate_data=True,
            page_params=page_params,
        )

    def get_recipient_messages(
        self, phone: str, page_params: Params, query_params: dict
    ) -> paginate:
        return self.recipient_repository.advance_query(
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
            filter_params={"phone": phone},
            paginate_data=True,
            page_params=page_params,
        )
