import json

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from quantum_notify_auth.util import AccountTypeEnum

from app.constants import (
    CACHE_KEY,
    DEFAULT_TRADE_NAME,
    KAFKA_RECOVERY_QUEUE,
    SMS_BATCH_SIZE,
    SMS_REQUEST_SIZE,
    SMS_REQUEST_TOPIC,
)
from app.core.exceptions import AppException, HTTPException
from app.models import SmsModel
from app.producer import KafkaPublisher
from app.repositories import (
    MessageTypeRepository,
    RecipientRepository,
    SenderIdRepository,
    SmsBatchRepository,
    SmsRepository,
)
from app.schema.v1 import MessageTypeSchema, SenderIdSchema
from app.services import RedisService
from app.utils import alphanumeric_string, load_in_batches, remove_none_fields

from .sms_batch_controller import SmsBatchController


class SmsController:
    def __init__(
        self,
        sms_repository: SmsRepository,
        sms_batch_repository: SmsBatchRepository,
        recipient_repository: RecipientRepository,
        message_type_repository: MessageTypeRepository,
        sender_id_repository: SenderIdRepository,
        sms_batch_controller: SmsBatchController,
        redis_service: RedisService,
    ):
        self.sms_repository = sms_repository
        self.sms_batch_repository = sms_batch_repository
        self.recipient_repository = recipient_repository
        self.message_type_repository = message_type_repository
        self.sender_id_repository = sender_id_repository
        self.sms_batch_controller = sms_batch_controller
        self.redis_service = redis_service
        self.cache_key = "sms_{}_{}"

    def send_sms(self, auth_user: dict, obj_data: dict) -> dict:
        user_id = auth_user.get("id")
        obj_data["type"] = obj_data.get("type").lower()
        self.validate_sender(user_id=user_id, sender=obj_data.get("sender"))
        message_type = self.validate_message_type(
            user_id=user_id, msg_type=obj_data.get("type")
        )
        obj_data["priority"] = message_type.get("priority")
        obj_data["trade_name"], obj_data["queue"] = self.message_queue(
            auth_user=auth_user, message_type=obj_data.get("type")
        )
        sms = self.create_sms_record(user_id=user_id, obj_data=obj_data)
        if sms.total_recipients > SMS_BATCH_SIZE:
            self.create_sms_request_task(obj_data=obj_data, sms=sms, auth_user=auth_user)
        else:
            obj_data["sms_id"] = str(sms.id)
            obj_data["user_id"] = user_id
            self.sms_batch_controller.create_sms_batch(
                obj_data=obj_data,
                metadata={"queue": obj_data.get("queue"), "retry": KAFKA_RECOVERY_QUEUE},
            )
        return {"id": sms.id, "is_success": True}

    def send_odoo_sms(self, auth_user: dict, obj_data: dict) -> dict:
        obj_data["odoo"] = True
        return self.send_sms(auth_user, obj_data)

    def validate_sender(self, user_id: str, sender: str):
        try:
            sender_id = self.redis_service.get(
                CACHE_KEY.format(user_id, sender)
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
        self.redis_service.set(name=CACHE_KEY.format(user_id, sender), value=value)
        return value

    def validate_message_type(self, msg_type: str, user_id: str):
        try:
            message_type = self.redis_service.get(
                CACHE_KEY.format(user_id, msg_type),
            ) or self.message_type(msg_type, user_id)
        except HTTPException:
            message_type = self.message_type(msg_type, user_id)
        message_type = json.loads(message_type)
        if not message_type.get("is_active"):
            raise AppException.BadRequestException(
                error_message=f"MessageTypeError({msg_type}) not activated"
            )
        return message_type

    # noinspection PyMethodMayBeStatic
    def message_type(self, msg_type: str, user_id: str):
        message_type = self.message_type_repository.find(
            filter_param={"user_id": user_id, "type": msg_type}
        )
        value = MessageTypeSchema.model_validate(message_type).model_dump_json()
        self.redis_service.set(name=CACHE_KEY.format(user_id, msg_type), value=value)
        return value

    def create_sms_record(self, user_id: str, obj_data: dict):
        return self.sms_repository.create(
            obj_in={
                "user_id": user_id,
                "sender": obj_data.get("sender"),
                "message": obj_data.get("message"),
                "type": obj_data.get("type"),
                "tags": obj_data.get("tags"),
                "total_recipients": len(obj_data.get("recipients")),
                "require_callback": bool(obj_data.get("webhook_url")),
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    def create_sms_request_task(self, obj_data: dict, sms: SmsModel, auth_user: dict):
        from app.tasks import publish_to_rabbitmq

        recipients = obj_data.get("recipients")
        kafka_sender = alphanumeric_string(obj_data.get("trade_name"))
        kafka_topic = SMS_REQUEST_TOPIC.format(
            f"{kafka_sender}_{obj_data.get('type')}"
        ).upper()
        for batch in load_in_batches(data=recipients, size=SMS_REQUEST_SIZE):
            message = {
                "data": {
                    "user_id": auth_user.get("id"),
                    "sms_id": str(sms.id),
                    "sender": sms.sender,
                    "trade_name": obj_data.get("trade_name"),
                    "recipients": batch,
                    "message": sms.message,
                    "type": sms.type,
                    "priority": obj_data.get("priority"),
                    "webhook_url": obj_data.get("webhook_url"),
                    "odoo": bool(obj_data.get("odoo")),
                },
                "metadata": {
                    "topic": kafka_topic,
                    "queue": obj_data.get("queue"),
                    "retry": KAFKA_RECOVERY_QUEUE,
                },
            }
            try:
                KafkaPublisher.publish_to_kafka(kafka_topic, message)
            except AppException.BadRequestException:
                publish_to_rabbitmq(queue=KAFKA_RECOVERY_QUEUE, data=message)
        self.sms_repository.update_by_id(obj_id=sms.id, obj_in={"status": "successful"})
        return None

    # noinspection PyMethodMayBeStatic
    def message_queue(self, auth_user: dict, message_type: str):
        if auth_user.get("type") == AccountTypeEnum.business_account_user.value:
            trade_name = auth_user.get("business").get("trade_name")
        else:
            trade_name = DEFAULT_TRADE_NAME
        return trade_name, f"{trade_name}_{message_type}".lower()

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
            filter_param={"sms_id": sms_id},
            paginate_data=True,
            page_params=page_params,
        )

    def get_sms_recipients(self, sms_id: str, page_params: Params) -> paginate:
        batches = self.sms_batch_repository.find_all(filter_param={"sms_id": sms_id})
        return self.recipient_repository.advance_query(
            contains={"batch_id": [str(batch.id) for batch in batches]},
            paginate_data=True,
            page_params=page_params,
        )

    def get_recipient_messages(self, phone: str, page_params: Params) -> paginate:
        return self.recipient_repository.find_all(
            filter_param={"phone": phone},
            paginate_data=True,
            page_params=page_params,
        )
