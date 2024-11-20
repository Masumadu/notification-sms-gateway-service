from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.constants import SMS_REQUEST_BATCH_SIZE
from app.core.exceptions import AppException, HTTPException
from app.producer import publish_to_kafka
from app.repositories import RecipientRepository, SmsRepository, SmsTaskRepository
from app.services import RedisService
from app.utils import (
    http_request_with_exc_handler,
    load_in_batches,
    remove_none_fields,
    to_dict,
)
from config import settings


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
        user_id = auth_user.get("id")
        self.validate_sender(user_id, obj_data.get("sender"))
        msg_type = self.validate_message_type(obj_data.get("type"), user_id)
        obj_data["priority"] = msg_type.get("priority")
        sms = self.create_sms_record(user_id=user_id, obj_data=obj_data)
        self.create_sms_request_task(
            obj_data=obj_data,
            sms_id=str(sms.id),
            auth_user=auth_user,
            odoo=obj_data.get("odoo"),
        )
        return {"id": sms.id, "is_success": True}

    def send_odoo_sms(self, auth_user: dict, obj_data: dict) -> dict:
        obj_data["odoo"] = True
        return self.send_sms(auth_user, obj_data)

    def validate_sender(self, user_id: str, sender: str):
        try:
            sender_id = self.redis_service.get(f"{user_id}_{sender}") or self.sender(
                sender, user_id
            )
        except HTTPException:
            sender_id = self.sender(sender, user_id)
        sender_id = to_dict(sender_id)
        if not sender_id.get("is_active"):
            raise AppException.BadRequestException(
                error_message=f"SenderError({sender} not activated)"
            )
        return sender_id

    # noinspection PyMethodMayBeStatic
    def sender(self, sender: str, user_id: str):
        try:
            response = http_request_with_exc_handler(
                url=f"{settings.sms_manager_base_url}/sender-id/{sender}/{user_id}/verify",
                method="get",
                headers={
                    "Authorization": "Bearer eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJFZEt5cVRNYnEwbmlHY0hjejZyODNUTkJTVWJFcDE4ZGFrVWFLdGI3UmxNIn0.eyJleHAiOjE3NjI3NjkxMTEsImlhdCI6MTczMTMxOTUxMSwianRpIjoiMjEzOTYyZDgtMGY1Ni00NDk4LWI0MzUtN2Y5YmNhNmQ5MjZkIiwiaXNzIjoiaHR0cDovL2xvY2FsaG9zdDo4MDgwL3JlYWxtcy9ub3RpZmljYXRpb25fc2VydmVyIiwiYXVkIjoiYWNjb3VudCIsInN1YiI6ImY4NDU2MGIwLTZiNWMtNGNhOS1iYWE0LTNmOTA4NGY3N2U3MSIsInR5cCI6IkJlYXJlciIsImF6cCI6Im5vdGlmaWNhdGlvbl9zZXJ2ZXIiLCJzZXNzaW9uX3N0YXRlIjoiNjE2NWE3ZjUtMDUyMi00NzEzLWExN2EtZjRiMjBjY2YyODFjIiwiYWNyIjoiMSIsImFsbG93ZWQtb3JpZ2lucyI6WyIvKiJdLCJyZWFsbV9hY2Nlc3MiOnsicm9sZXMiOlsib2ZmbGluZV9hY2Nlc3MiLCJ1bWFfYXV0aG9yaXphdGlvbiIsImRlZmF1bHQtcm9sZXMtbm90aWZpY2F0aW9uX3NlcnZlciJdfSwicmVzb3VyY2VfYWNjZXNzIjp7ImFjY291bnQiOnsicm9sZXMiOlsibWFuYWdlLWFjY291bnQiLCJtYW5hZ2UtYWNjb3VudC1saW5rcyIsInZpZXctcHJvZmlsZSJdfX0sInNjb3BlIjoicHJvZmlsZSBlbWFpbCBVc2VySWQiLCJzaWQiOiI2MTY1YTdmNS0wNTIyLTQ3MTMtYTE3YS1mNGIyMGNjZjI4MWMiLCJlbWFpbF92ZXJpZmllZCI6ZmFsc2UsInByZWZlcnJlZF91c2VybmFtZSI6IjgzZmVjMmEzLWEwZDctNGI3Zi05YzBmLWNhZWFkNzQyNWRhYiIsImlkIjoiODNmZWMyYTMtYTBkNy00YjdmLTljMGYtY2FlYWQ3NDI1ZGFiIn0.FD_NqWab9YQFSP2JMak3xY4gduYTnonkaj5htweKbmFA9oAvM_p8evwckf12sOTz4ofSS3Cjc6_UaWE1KMSf1bYPsUH4pbGpPMBmM6DLPB9anwr1WiDQIEAAlcLReREEzUG8LGAjqM7dn6mKn8DkWx6cDcU86gApHjveGAPKJo7h2M-tMga19zGBKyRD6QRzcCM03umgCWqJweujUC_g9QuwYEfbZsHwQ2l5eOQYrn4ErqWEhgqx2proHwneuAIcEG4Cx0s_nM3nXJF36ziKNove1gNdJ_8bvXzW0FHted7MZiYktWx7lnNXbYqu00KO5WfwuPPdSzk2tZJ1ECMsAg"  # noqa
                },
            )
            return response.json()
        except AppException.BadRequestException as exc:
            raise AppException.NotFoundException(
                error_message=f"SenderError{sender, exc}"
            )

    def validate_message_type(self, msg_type: str, user_id: str):
        try:
            message_type = self.redis_service.get(
                f"{user_id}_{msg_type}"
            ) or self.message_type(msg_type, user_id)
        except HTTPException:
            message_type = self.message_type(msg_type, user_id)
        message_type = to_dict(message_type)
        if not message_type.get("is_active"):
            raise AppException.BadRequestException(
                error_message=f"MessageTypeError({msg_type} not activated)"
            )
        return message_type

    # noinspection PyMethodMayBeStatic
    def message_type(self, type_: str, user_id: str):
        try:
            response = http_request_with_exc_handler(
                url=f"{settings.sms_manager_base_url}/message-type/{type_}/{user_id}/verify",
                method="get",
                headers={
                    "Authorization": "Bearer eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJFZEt5cVRNYnEwbmlHY0hjejZyODNUTkJTVWJFcDE4ZGFrVWFLdGI3UmxNIn0.eyJleHAiOjE3NjI3NjkxMTEsImlhdCI6MTczMTMxOTUxMSwianRpIjoiMjEzOTYyZDgtMGY1Ni00NDk4LWI0MzUtN2Y5YmNhNmQ5MjZkIiwiaXNzIjoiaHR0cDovL2xvY2FsaG9zdDo4MDgwL3JlYWxtcy9ub3RpZmljYXRpb25fc2VydmVyIiwiYXVkIjoiYWNjb3VudCIsInN1YiI6ImY4NDU2MGIwLTZiNWMtNGNhOS1iYWE0LTNmOTA4NGY3N2U3MSIsInR5cCI6IkJlYXJlciIsImF6cCI6Im5vdGlmaWNhdGlvbl9zZXJ2ZXIiLCJzZXNzaW9uX3N0YXRlIjoiNjE2NWE3ZjUtMDUyMi00NzEzLWExN2EtZjRiMjBjY2YyODFjIiwiYWNyIjoiMSIsImFsbG93ZWQtb3JpZ2lucyI6WyIvKiJdLCJyZWFsbV9hY2Nlc3MiOnsicm9sZXMiOlsib2ZmbGluZV9hY2Nlc3MiLCJ1bWFfYXV0aG9yaXphdGlvbiIsImRlZmF1bHQtcm9sZXMtbm90aWZpY2F0aW9uX3NlcnZlciJdfSwicmVzb3VyY2VfYWNjZXNzIjp7ImFjY291bnQiOnsicm9sZXMiOlsibWFuYWdlLWFjY291bnQiLCJtYW5hZ2UtYWNjb3VudC1saW5rcyIsInZpZXctcHJvZmlsZSJdfX0sInNjb3BlIjoicHJvZmlsZSBlbWFpbCBVc2VySWQiLCJzaWQiOiI2MTY1YTdmNS0wNTIyLTQ3MTMtYTE3YS1mNGIyMGNjZjI4MWMiLCJlbWFpbF92ZXJpZmllZCI6ZmFsc2UsInByZWZlcnJlZF91c2VybmFtZSI6IjgzZmVjMmEzLWEwZDctNGI3Zi05YzBmLWNhZWFkNzQyNWRhYiIsImlkIjoiODNmZWMyYTMtYTBkNy00YjdmLTljMGYtY2FlYWQ3NDI1ZGFiIn0.FD_NqWab9YQFSP2JMak3xY4gduYTnonkaj5htweKbmFA9oAvM_p8evwckf12sOTz4ofSS3Cjc6_UaWE1KMSf1bYPsUH4pbGpPMBmM6DLPB9anwr1WiDQIEAAlcLReREEzUG8LGAjqM7dn6mKn8DkWx6cDcU86gApHjveGAPKJo7h2M-tMga19zGBKyRD6QRzcCM03umgCWqJweujUC_g9QuwYEfbZsHwQ2l5eOQYrn4ErqWEhgqx2proHwneuAIcEG4Cx0s_nM3nXJF36ziKNove1gNdJ_8bvXzW0FHted7MZiYktWx7lnNXbYqu00KO5WfwuPPdSzk2tZJ1ECMsAg"  # noqa
                },
            )
            return response.json()
        except AppException.BadRequestException as exc:
            raise AppException.NotFoundException(
                error_message=f"MessageTypeError{type_, exc}"
            )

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

    def create_sms_request_task(
        self, obj_data: dict, sms_id: str, auth_user: dict, odoo: bool = False
    ):
        recipients = obj_data.get("recipients")
        kafka_topic = f"{obj_data.get('sender')}_{obj_data.get('type')}_request".upper()
        for batch in load_in_batches(data=recipients, size=SMS_REQUEST_BATCH_SIZE):
            publish_to_kafka(
                kafka_topic,
                {
                    "sms_id": sms_id,
                    "total_recipients": len(recipients),
                    "sender": obj_data.get("sender"),
                    "recipients": batch,
                    "message": obj_data.get("message"),
                    "type": obj_data.get("type"),
                    "priority": obj_data.get("priority"),
                    "webhook_url": obj_data.get("webhook_url"),
                    "odoo_format": odoo,
                    "user_id": auth_user.get("id"),
                    "origin": kafka_topic,
                    "queue_name": self.message_queue(auth_user, obj_data.get("type")),
                },
            )
        self.sms_repository.update_by_id(obj_id=sms_id, obj_in={"status": "successful"})
        return None

    # noinspection PyMethodMayBeStatic
    def message_queue(self, auth_user: dict, message_type: str):
        if auth_user.get("type") == "business":
            return f"{auth_user.get('profile').get('trade_name')}_{message_type}".lower()
        return f"sms_{message_type}"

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
