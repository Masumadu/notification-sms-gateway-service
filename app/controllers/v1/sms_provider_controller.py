from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.models import SmsProviderModel
from app.repositories import SmsProviderRepository


class SmsProviderController:
    def __init__(self, sms_provider_repository: SmsProviderRepository):
        self.sms_provider_repository = sms_provider_repository

    def add_provider_code(self, auth_user: dict, obj_data: dict) -> dict:
        result: SmsProviderModel = self.sms_provider_repository.create(
            obj_in={
                **obj_data,
                "created_by": auth_user.get("id"),
                "updated_by": auth_user.get("id"),
            }
        )
        return result

    def get_all_codes(self, page_params: Params, query_params: dict) -> paginate:
        return self.sms_provider_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            paginate_data=True,
            page_params=page_params,
        )

    def delete_code(self, auth_user: dict, obj_id: str):
        self.sms_provider_repository.update(
            filter_params={"code": obj_id},
            obj_in={
                "is_deleted": True,
                "deleted_at": datetime.utcnow(),
                "deleted_by": auth_user.get("id"),
            },
        )
        return None
