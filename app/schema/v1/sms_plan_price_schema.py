import uuid
from datetime import datetime
from decimal import Decimal
from typing import Union

from pydantic import BaseModel, Field, model_validator


class SmsPlanPriceSchema(BaseModel):
    id: uuid.UUID
    plan_id: uuid.UUID
    cost: Decimal
    rate_per_sms: Union[Decimal, None]
    currency: str
    tax_percentage: Union[Decimal, None]
    tax_amount: Union[Decimal, None]
    discount_percentage: Union[Decimal, None]
    discount_amount: Union[Decimal, None]
    payable_amount: Decimal
    is_active: bool
    activated_by: Union[uuid.UUID, None]
    effective_date: Union[datetime, None]
    expiration_date: Union[datetime, None]
    created_at: datetime
    created_by: uuid.UUID
    updated_by: uuid.UUID
    updated_at: datetime

    class Config:
        orm_mode = True


class CreatePlanPriceSchema(BaseModel):
    plan_id: uuid.UUID
    rate_per_sms: Decimal = Field(None, gt=0)
    cost: Decimal = Field(None, gt=0)
    currency: str
    tax_percentage: Decimal = Field(None, gt=0, le=100)
    tax_amount: Decimal = Field(None, gt=0)

    @model_validator(mode="after")
    def validate_plan_type(self):
        if self.tax_amount and self.tax_percentage:
            raise ValueError("one value required for tax")
        return self

    @model_validator(mode="after")
    def validate_plan_pricing(self):
        if self.cost and self.rate_per_sms:
            raise ValueError("one value required for pricing")
        return self
