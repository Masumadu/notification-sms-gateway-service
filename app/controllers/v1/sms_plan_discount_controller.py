from datetime import datetime
from decimal import Decimal

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.core.exceptions import AppException
from app.models import SmsPlanDiscountModel, SmsPlanPriceModel
from app.repositories import SmsPlanDiscountRepository

from .sms_plan_price_controller import SmsPlanPriceController


class SmsPlanDiscountController:
    def __init__(
        self,
        sms_plan_discount_repository: SmsPlanDiscountRepository,
        sms_plan_price_controller: SmsPlanPriceController,
    ):
        self.sms_plan_discount_repository = sms_plan_discount_repository
        self.sms_plan_price_controller = sms_plan_price_controller

    def create_discount(self, auth_user: dict, obj_data: dict) -> SmsPlanDiscountModel:
        user_id = auth_user.get("id")
        return self.sms_plan_discount_repository.create(
            obj_in={
                "plan_id": obj_data.get("plan_id"),
                "percentage": obj_data.get("percentage"),
                "amount": obj_data.get("amount"),
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    def get_all_discounts(self, pagination: Params) -> paginate:
        return self.sms_plan_discount_repository.index(
            page_params=pagination, paginate_data=True
        )

    def get_discount(self, auth_user: dict, obj_id: str) -> SmsPlanDiscountModel:
        return self.sms_plan_discount_repository.find_by_id(obj_id=obj_id)

    def activate_discount(self, auth_user: dict, obj_data: dict):
        unactivated_discount: SmsPlanDiscountModel = (
            self.sms_plan_discount_repository.find(
                filter_param={"id": obj_data.get("discount_id"), "is_active": False}
            )
        )
        self._validate_existing_discount(plan_id=unactivated_discount.plan_id)
        price_to_apply_discount_to: SmsPlanPriceModel = self._get_plan_price(
            plan_id=unactivated_discount.plan_id
        )
        activated_discount: SmsPlanDiscountModel = (
            self.sms_plan_discount_repository.update_by_id(
                obj_id=obj_data.get("discount_id"),
                obj_in={
                    "price_id": price_to_apply_discount_to.id,
                    "percentage": self._discount_percent(
                        discount_percent=unactivated_discount.percentage,
                        discount_amount=unactivated_discount.amount,
                        cost=price_to_apply_discount_to.cost,
                    ),
                    "amount": self._discount_amount(
                        discount_percent=unactivated_discount.percentage,
                        discount_amount=unactivated_discount.amount,
                        cost=price_to_apply_discount_to.cost,
                    ),
                    "is_active": True,
                    "effective_date": datetime.utcnow(),
                    "activated_by": auth_user.get("id"),
                    "expiration_date": obj_data.get("expiration"),
                    "updated_by": auth_user.get("id"),
                },
            )
        )
        self._update_plan_price(
            plan_price_id=price_to_apply_discount_to.id,
            discount_amount=activated_discount.amount,
            discount_percentage=activated_discount.percentage,
            payable_amount=self.sms_plan_price_controller.payable_amount(
                cost=price_to_apply_discount_to.cost,
                discount_amount=activated_discount.amount,
                tax_amount=price_to_apply_discount_to.tax_amount,
            ),
        )
        return activated_discount

    def _validate_existing_discount(self, plan_id: str):
        try:
            self.sms_plan_discount_repository.find(
                filter_param={"plan_id": plan_id, "is_active": True},
            )
            raise AppException.BadRequestException(
                error_message="discount exists for plan"
            )
        except AppException.NotFoundException:
            return None

    # noinspection PyMethodMayBeStatic
    def _discount_amount(
        self, discount_percent: Decimal, discount_amount: Decimal, cost: Decimal
    ):
        if not discount_amount:
            return round(Decimal((discount_percent / 100)) * Decimal(cost), 5)
        return discount_amount

    # noinspection PyMethodMayBeStatic
    def _discount_percent(
        self, discount_percent: Decimal, discount_amount: Decimal, cost: Decimal
    ):
        if not discount_percent:
            return round(Decimal((discount_amount * 100)) / Decimal(cost), 5)
        return discount_percent

    def _get_plan_price(self, plan_id: str):
        return self.sms_plan_price_controller.sms_plan_price_repository.find(
            filter_param={"plan_id": plan_id, "is_active": True}
        )

    def _update_plan_price(
        self,
        plan_price_id: str,
        discount_percentage: Decimal,
        discount_amount: Decimal,
        payable_amount: Decimal,
    ):
        self.sms_plan_price_controller.sms_plan_price_repository.update_by_id(
            obj_id=plan_price_id,
            obj_in={
                "discount_percentage": discount_percentage,
                "discount_amount": discount_amount,
                "payable_amount": payable_amount,
            },
        )

    def deactivate_discount(self, auth_user: dict, obj_id: str) -> SmsPlanDiscountModel:
        discount_to_deactivate: SmsPlanDiscountModel = (
            self.sms_plan_discount_repository.find_by_id(obj_id=obj_id)
        )
        price_discount_was_applied_to: SmsPlanPriceModel = self._get_plan_price(
            plan_id=discount_to_deactivate.plan_id
        )
        self._update_plan_price(
            plan_price_id=discount_to_deactivate.price_id,
            discount_amount=Decimal(0),
            discount_percentage=Decimal(0),
            payable_amount=self.sms_plan_price_controller.payable_amount(
                cost=price_discount_was_applied_to.cost,
                discount_amount=Decimal(0),
                tax_amount=price_discount_was_applied_to.tax_amount,
            ),
        )
        return self.sms_plan_discount_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "is_active": False,
                "expiration_date": datetime.utcnow(),
                "updated_by": auth_user.get("id"),
            },
        )
