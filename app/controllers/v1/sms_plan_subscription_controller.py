from datetime import datetime, timedelta

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.models import SmsPlanModel
from app.repositories import SmsPlanRepository, SmsPlanSubscriptionRepository
from app.utils import remove_none_fields


class SmsPlanSubscriptionController:
    def __init__(
        self,
        sms_plan_subscription_repository: SmsPlanSubscriptionRepository,
        sms_plan_repository: SmsPlanRepository,
    ):
        self.sms_plan_subscription_repository = sms_plan_subscription_repository
        self.sms_plan_repository = sms_plan_repository

    def get_all_plan_subscriptions(
        self, query_params: dict, page_params: Params
    ) -> paginate:
        result = self.sms_plan_subscription_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("order_by"),
            },
            filter_params=remove_none_fields(
                {"is_active": query_params.get("is_active")}
            ),
            paginate_data=True,
            page_params=page_params,
        )
        return result

    def get_plan_subscription(self, auth_user: dict, page_params: Params):
        return self.sms_plan_subscription_repository.find_all(
            filter_param={"user_id": auth_user.get("id")},
            paginate_data=True,
            page_params=page_params,
        )

    def subscribe(self, auth_user: dict, obj_data: dict):
        user_id: str = auth_user.get("id")
        plan = self._get_plan(obj_data.get("plan_id"))
        return self.sms_plan_subscription_repository.create(
            obj_in={
                "user_id": user_id,
                "plan_id": obj_data.get("plan_id"),
                "limit": plan.max_sms,
                "is_active": True,
                "expiration_date": self._plan_expiration(plan=plan),
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    # noinspection PyMethodMayBeStatic
    def _plan_expiration(self, plan: SmsPlanModel):
        plan_expiration = {
            "is_daily": timedelta(days=1),
            "is_monthly": timedelta(days=30),
            "is_yearly": timedelta(days=365),
        }
        for plan_type, duration in plan_expiration.items():
            if getattr(plan, plan_type):
                return datetime.utcnow() + duration
        return None

    def _get_plan(self, plan_id: str):
        return self.sms_plan_repository.find(
            filter_param={"id": plan_id, "is_active": True}
        )

    def unsubscribe(self, auth_user: dict, subscription_id: str):
        return self.sms_plan_subscription_repository.update_by_id(
            obj_id=subscription_id,
            obj_in={"is_active": False, "updated_by": auth_user.get("id")},
        )
