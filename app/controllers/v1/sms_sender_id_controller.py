from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.constants import SenderIdStatusEnum
from app.core.exceptions import AppException
from app.models import SmsSenderIdModel
from app.repositories import SmsSenderIdRepository
from app.utils import remove_none_fields


class SmsSenderIdController:
    def __init__(self, sms_sender_id_repository: SmsSenderIdRepository):
        self.sender_id_repository = sms_sender_id_repository

    def create_sender_id(self, auth_user: dict, obj_data: dict):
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

    def get_sender_id(self, obj_id: str):
        return self.sender_id_repository.find_by_id(obj_id=obj_id)

    def delete_sender_id(self, auth_user: dict, obj_id: str) -> None:
        self.sender_id_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "is_deleted": True,
                "deleted_by": auth_user.get("id"),
                "deleted_at": datetime.utcnow(),
            },
        )
        return None

    def validate_sender_id(self, filter_param: dict) -> SmsSenderIdModel:
        result: SmsSenderIdModel = self.sender_id_repository.find(
            filter_param=filter_param
        )
        if result.status != SenderIdStatusEnum.approved:
            raise AppException.BadRequestException(error_message="sender not approved")
        return result

    def approve_sender_id(self, auth_user: dict, sender_id: str):
        return self.sender_id_repository.update_by_id(
            obj_id=sender_id,
            obj_in={
                "status": "approved",
                "approved_by": auth_user.get("id"),
                "approved_at": datetime.utcnow(),
            },
        )
