from datetime import datetime
from decimal import Decimal

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.core.exceptions import AppException
from app.models import SmsPlanPriceModel
from app.repositories import (
    SmsPlanDiscountRepository,
    SmsPlanPriceRepository,
    SmsPlanRepository,
)


class SmsPlanPriceController:
    def __init__(
        self,
        sms_plan_repository: SmsPlanRepository,
        sms_plan_price_repository: SmsPlanPriceRepository,
        sms_plan_discount_repository: SmsPlanDiscountRepository,
    ):
        self.sms_plan_repository = sms_plan_repository
        self.sms_plan_price_repository = sms_plan_price_repository
        self.sms_plan_discount_repository = sms_plan_discount_repository

    def create_price(self, auth_user: dict, obj_data: dict) -> SmsPlanPriceModel:
        plan = self._plan(obj_data.get("plan_id"))
        obj_data["cost"] = obj_data.get("cost") or self._cost(plan, obj_data)
        rate_per_sms = obj_data.get("rate_per_sms") or self._rate_per_sms(plan, obj_data)
        tax_amount = self._tax_amount(obj_data)
        tax_percentage = self._tax_percent(obj_data)
        discount_amount, discount_percentage = self._discount(
            plan_id=obj_data.get("plan_id")
        )
        payable_amount = self.payable_amount(
            cost=obj_data.get("cost"),
            discount_amount=discount_amount,
            tax_amount=tax_amount,
        )
        return self.sms_plan_price_repository.create(
            obj_in={
                "plan_id": obj_data.get("plan_id"),
                "cost": obj_data.get("cost"),
                "rate_per_sms": rate_per_sms,
                "currency": obj_data.get("currency"),
                "tax_percentage": tax_percentage,
                "tax_amount": tax_amount,
                "discount_amount": discount_amount,
                "discount_percentage": discount_percentage,
                "payable_amount": payable_amount,
                "created_by": auth_user.get("id"),
                "updated_by": auth_user.get("id"),
            }
        )

    # noinspection PyMethodMayBeStatic
    def _cost(self, plan, obj_data: dict):
        if not plan.max_sms:
            raise AppException.BadRequestException(
                error_message="invalid pricing for plan"
            )
        return obj_data.get("rate_per_sms") * plan.max_sms

    # noinspection PyMethodMayBeStatic
    def _rate_per_sms(self, plan, obj_data: dict):
        if not plan.max_sms:
            return None
        return obj_data.get("cost") / plan.max_sms

    def _plan(self, plan_id: str):
        return self.sms_plan_repository.find_by_id(plan_id)

    # noinspection PyMethodMayBeStatic
    def _tax_amount(self, obj_data: dict):
        tax_amount = obj_data.get("tax_amount") or 0
        if not obj_data.get("tax_amount"):
            tax_percent = obj_data.get("tax_percentage") or 0
            return round(Decimal((tax_percent / 100)) * obj_data.get("cost"), 5)
        return tax_amount

    # noinspection PyMethodMayBeStatic
    def _tax_percent(self, obj_data: dict):
        tax_percentage = obj_data.get("tax_percentage") or 0
        if not tax_percentage:
            tax_amount = obj_data.get("tax_amount") or 0
            return round(Decimal((tax_amount * 100)) / obj_data.get("cost"), 5)
        return tax_percentage

    def _discount(self, plan_id: str):
        try:
            discount = self.sms_plan_discount_repository.find(
                filter_param={"plan_id": plan_id, "is_active": True}
            )
            return discount.amount, discount.percentage
        except AppException.NotFoundException:
            return 0, 0

    # noinspection PyMethodMayBeStatic
    def payable_amount(
        self, cost: Decimal, discount_amount: Decimal, tax_amount: Decimal
    ) -> Decimal:
        return (cost - discount_amount) + tax_amount

    def activate_price(self, auth_user: dict, obj_id: str):
        price: SmsPlanPriceModel = self.sms_plan_price_repository.find(
            filter_param={"id": obj_id, "is_active": False}
        )
        self._deactivate_old_price(user_id=auth_user.get("id"), plan_id=price.plan_id)
        return self.sms_plan_price_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "is_active": True,
                "effective_date": datetime.utcnow(),
                "activated_by": auth_user.get("id"),
            },
        )

    def _deactivate_old_price(self, user_id: str, plan_id: str):
        try:
            return self.sms_plan_price_repository.update(
                filter_params={"plan_id": plan_id, "is_active": True},
                obj_in={
                    "is_active": False,
                    "expiration_date": datetime.utcnow(),
                    "updated_by": user_id,
                },
            )
        except AppException.NotFoundException:
            return None

    def get_all_prices(self, pagination: Params) -> paginate:
        return self.sms_plan_price_repository.index(
            page_params=pagination, paginate_data=True
        )

    def get_price(self, auth_user: dict, obj_id: str) -> SmsPlanPriceModel:
        return self.sms_plan_price_repository.find_by_id(obj_id=obj_id)
