import uuid
from datetime import datetime
from decimal import Decimal
from typing import List, Union

from fastapi import Query
from pydantic import BaseModel, Field

from app.constants import SmsProviderEnum, SmsRouteEnum, SortOrderEnum


class SmsRouteSchema(BaseModel):
    id: uuid.UUID
    recipient: SmsProviderEnum
    route: SmsRouteEnum
    cost_per_sms: Union[Decimal, None]
    message_type: Union[str, None]
    priority: int
    is_active: bool
    created_at: datetime
    created_by: Union[uuid.UUID, None]
    updated_at: datetime
    updated_by: Union[uuid.UUID, None]
    is_deleted: bool
    deleted_at: Union[datetime, None]
    deleted_by: Union[uuid.UUID, None]

    class Config:
        orm_mode = True


class AddSmsRouteSchema(BaseModel):
    recipient: SmsProviderEnum
    route: SmsRouteEnum
    cost_per_sms: Decimal
    message_type: str
    priority: int = Field(ge=1, le=10)
    is_active: bool = False

    class Config:
        use_enum_values = True


class UpdateSmsRouteSchema(BaseModel):
    recipient: SmsProviderEnum = None
    route: SmsRouteEnum = None
    cost_per_sms: Decimal = None
    message_type: str = None
    priority: Union[int, None] = Field(None, ge=1, le=10)
    is_active: Union[bool, None] = None

    class Config:
        use_enum_values = True


class SmsRouteQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    is_active: Union[bool] = Query(True)
    sort_order: Union[SortOrderEnum, None] = Query(SortOrderEnum.desc)
    sort_by: Union[str, None] = Query("created_at")


class ResetRouteSchema(BaseModel):
    id: uuid.UUID
    # cost_per_sms: Decimal
    priority: int = Field(ge=1, le=10)


class SmsRouteResetSchema(BaseModel):
    routes: List[ResetRouteSchema]
