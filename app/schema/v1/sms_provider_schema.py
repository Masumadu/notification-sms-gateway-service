import uuid
from datetime import date as python_date
from datetime import datetime
from decimal import Decimal
from typing import Any, Union

from fastapi import Query
from pydantic import BaseModel, Field

from app.constants import ProviderReportStatusEnum, SmsProviderEnum, SortOrderEnum


class SmsProviderSchema(BaseModel):
    id: uuid.UUID
    provider: SmsProviderEnum
    code: Union[str, None]
    is_telco: Union[bool, None]
    country: Union[str, None]
    is_deleted: bool
    created_at: datetime
    created_by: Union[uuid.UUID, None]
    updated_at: datetime
    updated_by: Union[uuid.UUID, None]
    deleted_at: Union[datetime, None]
    deleted_by: Union[uuid.UUID, None]

    class Config:
        orm_mode = True


class AddSmsProviderSchema(BaseModel):
    provider: SmsProviderEnum = Field(alias="name")
    code: str = Field(alias="prefix", min_length=3, max_length=3)

    class Config:
        use_enum_values = True


class SmsProviderQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(SortOrderEnum.desc)
    sort_by: Union[str, None] = Query("created_at")


class SmsProviderReportSchema(BaseModel):
    id: uuid.UUID
    delivery_report_id: Union[uuid.UUID]
    name: str = Field(serialization_alias="route")
    recipient: str
    recipient_network: Union[str, None]
    message_id: Union[str, None]
    acknowledged_date: Union[datetime, None]
    message_status: Union[str, None]
    message_status_date: Union[datetime, None]
    is_final_status: Union[bool, None]
    delivery_duration_sec: Union[Decimal, None]
    error: Union[Any, None]
    comment: Union[Any, None]

    class Config:
        orm_mode = True


class SmsProviderReportQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    recipient_network: Union[SmsProviderEnum, None] = Query(None)
    status: Union[ProviderReportStatusEnum, None] = Query(None)
    is_final_status: Union[bool, None] = Query(None)
    date: Union[python_date, None] = Query(None)
    min_date: Union[python_date, None] = Query(None)
    max_date: Union[python_date, None] = Query(None)
    date_column: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(SortOrderEnum.desc)
    sort_by: Union[str, None] = Query("created_at")

    class Config:
        use_enum_values = True
