from amqp import exceptions as amqp_exc
from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from kombu import exceptions as kombu_exc

from app.constants import SMS_BATCH_SIZE
from app.core.exceptions import AppException, HTTPException
from app.core.service_interfaces import SmsData
from app.models import RecipientModel
from app.repositories import RecipientRepository, SmsRepository, SmsTaskRepository
from app.services import RedisService
from app.utils import http_request_with_exc_handler, load_in_batches, remove_none_fields


class SmsController:
    def __init__(
        self,
        sms_repository: SmsRepository,
        sms_task_repository: SmsTaskRepository,
        recipient_repository: RecipientRepository,
        redis_service: RedisService,
    ):
        self.sms_repository = sms_repository
        self.sms_task_repository = sms_task_repository
        self.recipient_repository = recipient_repository
        self.redis_service = redis_service

    def send_sms(self, auth_user: dict, obj_data: dict) -> dict:
        # todo: validate the sender id by making a request to sms manager service
        # self.validate_sender_id(user_id, obj_data.get("sender"))
        sms = self.create_sms_record(user_id=auth_user.get("id"), obj_data=obj_data)
        self.create_task(obj_data=obj_data, sms_id=str(sms.id), auth_user=auth_user)
        return {"id": sms.id, "is_success": True}

    def send_odoo_sms(self, auth_user: dict, obj_data: dict) -> dict:
        # todo: validate the sender id by making a request to sms manager service
        # self.validate_sender_id(user_id, obj_data.get("sender"))
        sms = self.create_sms_record(user_id=auth_user.get("id"), obj_data=obj_data)
        self.create_task(
            obj_data=obj_data, sms_id=str(sms.id), auth_user=auth_user, odoo=True
        )
        return {"id": sms.id, "is_success": True}

    def validate_sender(self, user_id: str, sender_id: str):
        try:
            sender = self.redis_service.get(f"{user_id}_{sender_id}") or self.sender()
        except HTTPException:
            sender = self.sender()
        if sender.get("status") != "approved":
            raise AppException.BadRequestException(error_message="sender not approved")
        return sender

    # noinspection PyMethodMayBeStatic
    def sender(self):
        try:
            response = http_request_with_exc_handler(
                url="sms_manager_service", method="get"
            )
            return response.json()
        except (AppException.InternalServerException, AppException.BadRequestException):
            return {}

    def create_sms_record(self, user_id: str, obj_data: dict):
        return self.sms_repository.create(
            obj_in={
                "user_id": user_id,
                "sender": obj_data.get("sender"),
                "message": obj_data.get("message"),
                "type": obj_data.get("type"),
                "tags": obj_data.get("tags"),
                "total_recipients": len(obj_data.get("recipients")),
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    # noinspection PyMethodMayBeStatic
    def create_task(
        self, obj_data: dict, sms_id: str, auth_user: dict, odoo: bool = False
    ):
        from app.tasks import sms_task

        user_id = auth_user.get("id")
        bulk_recipients = obj_data.get("recipients")
        for batch in load_in_batches(data=bulk_recipients, size=SMS_BATCH_SIZE):
            try:
                task = self.sms_task_repository.create(
                    obj_in={
                        "sms_id": sms_id,
                        "total_recipients": len(batch),
                        "created_by": user_id,
                        "updated_by": user_id,
                    }
                )
                RecipientModel.bulk_insert(str(task.id), batch, user_id, odoo)
                sms_task(
                    sms_data=SmsData(
                        sender=obj_data.get("sender"),
                        recipients=batch,
                        message=obj_data.get("message"),
                        type_=obj_data.get("type"),
                        webhook_url=obj_data.get("webhook_url"),
                        odoo_format=odoo,
                    ),
                    user_id=user_id,
                    task_name="send_sms_task",
                    task_id=str(task.id),
                    queue=self.message_queue(auth_user, obj_data.get("type")),
                )
                self.sms_task_repository.update_by_id(
                    obj_id=task.id, obj_in={"status": "successful"}
                )
                self.sms_repository.update_by_id(
                    obj_id=sms_id, obj_in={"status": "successful"}
                )
            except (kombu_exc.KombuError, amqp_exc.AMQPError) as exc:
                raise AppException.InternalServerException(
                    error_message=f"CeleryBrokerError({exc})",
                    context=f"CeleryBrokerError({exc})",
                )
        return None

    # noinspection PyMethodMayBeStatic
    def message_queue(self, auth_user: dict, message_type: str):
        if auth_user.get("type") == "business":
            return f"{auth_user.get('profile').get('trade_name')}_{message_type}".lower()
        return "sms"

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

    def get_sms_tasks(self, sms_id: str, page_params: Params) -> paginate:
        return self.sms_task_repository.find_all(
            filter_param={"sms_id": sms_id},
            paginate_data=True,
            page_params=page_params,
        )

    def get_sms_recipients(self, sms_id: str, page_params: Params) -> paginate:
        tasks = self.sms_task_repository.find_all(filter_param={"sms_id": sms_id})
        return self.recipient_repository.advance_query(
            contains={"task_id": [str(task.id) for task in tasks]},
            paginate_data=True,
            page_params=page_params,
        )

    def get_recipient_messages(self, phone_number: str, page_params: Params) -> paginate:
        return self.recipient_repository.find_all(
            filter_param={"phone_number": phone_number},
            paginate_data=True,
            page_params=page_params,
        )
