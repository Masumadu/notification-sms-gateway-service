from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.constants import PlanTypeEnum
from app.models import SmsPlanModel
from app.repositories import SmsPlanRepository
from app.utils import remove_none_fields


class SmsPlanController:
    def __init__(self, sms_plan_repository: SmsPlanRepository):
        self.sms_plan_repository = sms_plan_repository

    def create_plan(self, auth_user: dict, obj_data: dict) -> SmsPlanModel:
        return self.sms_plan_repository.create(
            obj_in={
                "name": obj_data.get("name"),
                "description": obj_data.get("description"),
                "max_sms": obj_data.get("max_sms"),
                **self._plan_type(obj_data.get("plan_type")),
                "created_by": auth_user.get("id"),
                "updated_by": auth_user.get("id"),
            }
        )

    # noinspection PyMethodMayBeStatic
    def _plan_type(self, plan_type: PlanTypeEnum):
        return {type_.value: bool(plan_type == type_) for type_ in PlanTypeEnum}

    def get_all_plans(self, pagination: Params) -> paginate:
        return self.sms_plan_repository.index(page_params=pagination, paginate_data=True)

    def get_plan(self, auth_user: dict, obj_id: str) -> SmsPlanModel:
        return self.sms_plan_repository.find_by_id(obj_id=obj_id)

    def update_plan(self, obj_data: dict) -> SmsPlanModel:
        return self.sms_plan_repository.update_by_id(
            obj_id=obj_data.get("plan_id"),
            obj_in={
                **remove_none_fields(obj_data),
                **self._plan_type(obj_data.get("plan_type")),
            },
        )

    def activate_plan(self, auth_user: dict, obj_data: dict) -> SmsPlanModel:
        return self.sms_plan_repository.update(
            filter_params={"id": obj_data.get("plan_id"), "is_active": False},
            obj_in={
                "is_active": True,
                "activated_by": auth_user.get("id"),
                "activated_date": datetime.utcnow(),
                "expiration_date": obj_data.get("expiration"),
                "updated_by": auth_user.get("id"),
            },
        )
