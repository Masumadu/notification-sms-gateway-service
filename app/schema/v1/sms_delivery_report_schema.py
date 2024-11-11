import uuid
from datetime import date as ddate
from datetime import datetime
from typing import List, Union

from fastapi import Query
from pydantic import BaseModel

from app.constants import SmsDeliveryStatusEnum, SmsTypeEnum, SortOrderEnum

from .sms_provider_schema import SmsProviderReportSchema


class SmsDeliverReportSchema(BaseModel):
    id: uuid.UUID
    sms_id: uuid.UUID
    sms_type: SmsTypeEnum
    status: SmsDeliveryStatusEnum
    total_recipients: int
    success_count: int
    failure_count: int
    date_sent: Union[datetime, None]
    created_at: datetime
    updated_by: uuid.UUID
    updated_at: datetime
    route_report: List[SmsProviderReportSchema]

    class Config:
        orm_mode = True


class SmsDeliveryReportQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    status: Union[SmsDeliveryStatusEnum, None] = Query(None)
    date: Union[ddate, None] = Query(None)
    min_date: Union[ddate, None] = Query(None)
    max_date: Union[ddate, None] = Query(None)
    date_column: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(SortOrderEnum.desc)
    sort_by: Union[str, None] = Query("created_at")
