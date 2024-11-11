import uuid
from datetime import datetime
from typing import Union

from fastapi import Query
from pydantic import BaseModel

from app.constants import SortOrderEnum


class PlanSubscriptionSchema(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    plan_id: uuid.UUID
    limit: Union[int, None]
    usage: int
    is_active: bool
    effective_date: Union[datetime, None]
    expiration_date: Union[datetime, None]
    created_by: uuid.UUID
    created_at: datetime
    updated_by: uuid.UUID
    updated_at: datetime

    class Config:
        orm_mode = True


class CreatePlanSubscriptionSchema(BaseModel):
    plan_id: uuid.UUID


class PlanSubscriptionQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(None)
    order_by: Union[str, None] = Query(None)
    is_active: Union[bool, None] = Query(True)
