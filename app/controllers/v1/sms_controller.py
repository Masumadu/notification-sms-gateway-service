from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.constants import SMS_BATCH_SIZE
from app.core.exceptions import AppException, HTTPException
from app.producer import publish_to_kafka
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
        # todo: validate the message type by making a request to sms manager service
        # self.validate_message_type(obj_data.get("type"))
        sms = self.create_sms_record(user_id=auth_user.get("id"), obj_data=obj_data)
        self.create_task(obj_data=obj_data, sms_id=str(sms.id), auth_user=auth_user)
        return {"id": sms.id, "is_success": True}

    def send_odoo_sms(self, auth_user: dict, obj_data: dict) -> dict:
        # todo: validate the sender id by making a request to sms manager service
        # self.validate_sender_id(user_id, obj_data.get("sender"))
        # todo: validate the message type by making a request to sms manager service
        # self.validate_message_type(obj_data.get("type"))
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
            raise AppException.BadRequestException(
                error_message=f"SenderIdError{sender.get('name'), sender.get('status')}"
            )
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

    def validate_message_type(self, message_type: str):
        try:
            configured_message_types = (
                self.redis_service.get("configure_message_type")
                or self.configured_message_type()
            )
        except HTTPException:
            configured_message_types = self.configured_message_type()
        if message_type not in configured_message_types:
            raise AppException.BadRequestException(
                error_message=f"MessageTypeError({message_type}, not configured)"
            )
        return message_type

    # noinspection PyMethodMayBeStatic
    def configured_message_type(self):
        try:
            response = http_request_with_exc_handler(
                url="sms_manager_service_message_type", method="get"
            )
            response_data = response.json()

            return [data.get("type") for data in response_data]
        except (AppException.InternalServerException, AppException.BadRequestException):
            return []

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

    def create_task(
        self, obj_data: dict, sms_id: str, auth_user: dict, odoo: bool = False
    ):
        recipients = obj_data.get("recipients")
        for batch in load_in_batches(data=recipients, size=SMS_BATCH_SIZE):
            publish_to_kafka(
                "SMS_REQUEST",
                {
                    "id": sms_id,
                    "sender": obj_data.get("sender"),
                    "recipients": batch,
                    "message": obj_data.get("message"),
                    "type": obj_data.get("type"),
                    "webhook_url": obj_data.get("webhook_url"),
                    "odoo_format": odoo,
                    "user_id": auth_user.get("id"),
                    "queue_name": self.message_queue(auth_user, obj_data.get("type")),
                },
            )
        self.sms_repository.update_by_id(obj_id=sms_id, obj_in={"status": "successful"})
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
