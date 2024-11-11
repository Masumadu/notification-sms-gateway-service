import uuid
from datetime import datetime
from typing import Union

from pydantic import BaseModel, model_validator

from app.constants import PlanTypeEnum


class CreatePlanSchema(BaseModel):
    name: str
    description: str = None
    max_sms: int = None
    plan_type: PlanTypeEnum = None

    @model_validator(mode="after")
    def validate_plan_type(self):
        if not self.max_sms and not self.plan_type:
            raise ValueError("plan_type or max_sms must be set")
        return self


class UpdatePlanSchema(BaseModel):
    plan_id: uuid.UUID
    name: str = None
    description: str = None
    max_sms: int = None
    plan_type: PlanTypeEnum = None


class SmsPlanSchema(BaseModel):
    id: uuid.UUID
    name: str
    description: Union[str, None]
    max_sms: Union[int, None]
    is_daily: bool
    is_monthly: bool
    is_yearly: bool
    is_active: bool
    activated_by: Union[uuid.UUID, None]
    effective_date: Union[datetime, None]
    expiration_date: Union[datetime, None]
    created_by: uuid.UUID
    created_at: datetime
    updated_by: uuid.UUID
    updated_at: datetime
    is_deleted: bool
    deleted_by: Union[uuid.UUID, None]
    deleted_at: Union[datetime, None]

    class Config:
        from_attributes = True


class ActivateSmsPlanSchema(BaseModel):
    plan_id: uuid.UUID
    expiration: datetime = None
