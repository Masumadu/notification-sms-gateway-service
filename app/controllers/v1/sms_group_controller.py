from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.models import SmsGroupModel
from app.repositories import SmsGroupRepository
from app.utils import remove_none_fields


class SmsGroupController:
    def __init__(self, sms_group_repository: SmsGroupRepository):
        self.sms_group_repository = sms_group_repository

    def create_group(self, auth_user: dict, obj_data: dict) -> SmsGroupModel:
        user_id = auth_user.get("id")
        return self.sms_group_repository.create(
            obj_in={
                "user_id": user_id,
                "name": obj_data.get("name"),
                "description": obj_data.get("description"),
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    def get_all_groups(
        self, auth_user: dict, page_params: Params, query_params: dict
    ) -> paginate:
        return self.sms_group_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            filter_params=remove_none_fields({"user_id": auth_user.get("id")}),
            paginate_data=True,
            page_params=page_params,
        )

    def get_group(self, auth_user: dict, obj_id: str) -> SmsGroupModel:
        return self.sms_group_repository.find_by_id(obj_id=obj_id)

    def update_group(self, auth_user: dict, obj_data: dict) -> SmsGroupModel:
        return self.sms_group_repository.update_by_id(
            obj_id=obj_data.get("group_id"), obj_in=remove_none_fields(obj_data)
        )

    def delete_group(self, auth_user: dict, obj_id: str):
        self.sms_group_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "is_deleted": True,
                "deleted_by": auth_user.get("id"),
                "deleted_at": datetime.utcnow(),
            },
        )
        return None
