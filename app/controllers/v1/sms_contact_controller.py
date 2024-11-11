from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.models import SmsContactModel
from app.repositories import SmsContactRepository
from app.utils import remove_none_fields


class SmsContactController:
    def __init__(self, sms_contact_repository: SmsContactRepository):
        self.sms_contact_repository = sms_contact_repository

    def create_contact(self, auth_user: dict, obj_data: dict) -> SmsContactModel:
        user_id = auth_user.get("id")
        return self.sms_contact_repository.create(
            obj_in={
                "user_id": user_id,
                "group_id": obj_data.get("group_id"),
                "first_name": obj_data.get("first_name"),
                "last_name": obj_data.get("last_name"),
                "phone": obj_data.get("phone"),
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    def get_all_contact(
        self, auth_user: dict, page_params: Params, query_params: dict
    ) -> paginate:
        return self.sms_contact_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            filter_params=remove_none_fields({"user_id": auth_user.get("id")}),
            paginate_data=True,
            page_params=page_params,
        )

    def get_single_contact(self, auth_user: dict, obj_id: str) -> SmsContactModel:
        return self.sms_contact_repository.find_by_id(obj_id=obj_id)

    def update_contact(self, auth_user: dict, obj_data: dict) -> SmsContactModel:
        return self.sms_contact_repository.update_by_id(
            obj_id=obj_data.get("contact_id"), obj_in=remove_none_fields(obj_data)
        )

    def delete_contact(self, auth_user: dict, obj_id: str):
        self.sms_contact_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "is_deleted": True,
                "deleted_by": auth_user.get("id"),
                "deleted_at": datetime.utcnow(),
            },
        )
        return None
