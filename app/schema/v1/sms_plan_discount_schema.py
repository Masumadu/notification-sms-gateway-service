import uuid
from datetime import datetime
from decimal import Decimal
from typing import Union

from pydantic import BaseModel, Field, model_validator


class CreateSmsPlanDiscountSchema(BaseModel):
    plan_id: uuid.UUID
    percentage: Decimal = Field(None, gt=0, le=100)
    amount: Decimal = Field(None, gt=0)

    @model_validator(mode="after")
    def validate_value(self):
        if not self.percentage and not self.amount:
            raise ValueError("discount value must be set")
        if self.percentage and self.amount:
            raise ValueError("one value required for discount")
        return self


class SmsPlanDiscountSchema(BaseModel):
    id: uuid.UUID
    plan_id: uuid.UUID
    price_id: Union[uuid.UUID, None]
    percentage: Union[Decimal, None]
    amount: Union[Decimal, None]
    is_active: bool
    activated_by: Union[uuid.UUID, None]
    effective_date: Union[datetime, None]
    expiration_date: Union[datetime, None]
    created_by: uuid.UUID
    created_at: datetime
    updated_by: uuid.UUID
    updated_at: datetime

    class Config:
        orm_mode = True


class ActivateSmsPlanDiscountSchema(BaseModel):
    discount_id: uuid.UUID
    expiration: datetime = None
