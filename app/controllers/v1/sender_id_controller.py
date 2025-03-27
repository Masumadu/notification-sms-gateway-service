from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from quantum_notify_auth.utils import remove_none_fields

from app.repositories import SenderIdRepository
from app.schema.v1 import SenderIdSchema
from app.services import RedisService


class SenderIdController:
    def __init__(
        self, sender_id_repository: SenderIdRepository, redis_service: RedisService
    ):
        self.sender_id_repository = sender_id_repository
        self.redis_service = redis_service
        self.sms_cache = "sms_{}_{}"

    def add_sender_id(self, auth_user: dict, obj_data: dict):
        user_id = auth_user.get("id")
        return self.sender_id_repository.create(
            obj_in={
                "user_id": user_id,
                "sender": obj_data.get("sender"),
                "description": obj_data.get("description"),
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    def get_all_sender_id(
        self, auth_user: dict, page_params: Params, query_params: dict
    ) -> paginate:
        return self.sender_id_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            filter_params=remove_none_fields({"user_id": auth_user.get("id")}),
            paginate_data=True,
            page_params=page_params,
        )

    def delete_sender_id(self, auth_user: dict, obj_id: str) -> None:
        sender_id = self.sender_id_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "is_active": False,
                "is_deleted": True,
                "deleted_by": auth_user.get("id"),
                "deleted_at": datetime.utcnow(),
            },
        )
        self.redis_service.delete(
            self.sms_cache.format(sender_id.user_id, sender_id.sender)
        )
        return None

    def approve_sender_id(self, auth_user: dict, obj_id: str):
        sender_id = self.sender_id_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "is_active": True,
                "is_pending": False,
                "approved_by": auth_user.get("id"),
                "approved_at": datetime.utcnow(),
            },
        )
        self.redis_service.set(
            name=self.sms_cache.format(sender_id.user_id, sender_id.sender),
            value=SenderIdSchema.model_validate(sender_id).model_dump_json(),
        )
        return sender_id
    

    def deactivate_sender_id(self, auth_user: dict, obj_id: str):
        sender_id = self.sender_id_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "is_active": False,
                "is_pending": False,
                "updated_by": auth_user.get("id"),
                "updated_at": datetime.utcnow(),
            },
        )
        self.redis_service.set(
            name=self.sms_cache.format(sender_id.user_id, sender_id.sender),
            value=SenderIdSchema.model_validate(sender_id).model_dump_json(),
        )
        return sender_id
