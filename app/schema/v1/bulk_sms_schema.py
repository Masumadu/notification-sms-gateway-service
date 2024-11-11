import uuid
from datetime import date as ddate
from datetime import datetime
from typing import Any, List, Union

from fastapi import Query
from pydantic import BaseModel, Field, model_validator
from pydantic.functional_validators import BeforeValidator, field_validator
from typing_extensions import Annotated

from app.constants import SMS_CHARACTER_LIMIT, SortOrderEnum
from app.utils import is_gsm_7, validate_optional_fields, validate_phone_number

from .dynamic_schema import FieldAttribute, new_field
from .sms_delivery_report_schema import SmsDeliverReportSchema


class BulkSmsSchema(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    sender: str
    recipients: Union[List[Any], None]
    message: str
    type: Union[str, None]
    tags: Union[List[str], None]
    created_at: datetime
    delivery_report: List[SmsDeliverReportSchema]

    @model_validator(mode="before")
    def additional_fields(cls, values):  # noqa
        new_field(
            orm_object=values,
            field_attr=[
                FieldAttribute(
                    field="delivery_report", properties=[], method="get_delivery_report"
                ),
            ],
        )
        return values

    class Config:
        orm_mode = True


class SendBulkSmsSchema(BaseModel):
    sender: str
    recipients: List[Annotated[str, BeforeValidator(validate_phone_number)]]
    message: str = Field(max_length=SMS_CHARACTER_LIMIT)
    type: str = None
    tags: List[str] = None
    webhook_url: str = None

    _message_validator = field_validator("message")(is_gsm_7)

    class Config:
        use_enum_values = True


class BulkSMSWithTemplateSchema(BaseModel):
    sender: str = None
    recipients: List[Annotated[str, BeforeValidator(validate_phone_number)]]
    template_id: uuid.UUID = None
    template_name: str = None
    keywords: dict = None
    type: str = None
    tags: List[str] = None
    webhook_url: str = None

    @model_validator(mode="after")
    def validate_fields(self):
        return validate_optional_fields(
            data=self, optional_fields=["template_id", "template_name"]
        )

    class Config:
        use_enum_values = True


class BulkSmsQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    date: Union[ddate, None] = Query(None)
    min_date: Union[ddate, None] = Query(None)
    max_date: Union[ddate, None] = Query(None)
    date_column: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(SortOrderEnum.desc)
    sort_by: Union[str, None] = Query("created_at")


class OdooRecipients(BaseModel):
    uuid: str
    number: str


class SendBulkSmsOdooSchema(BaseModel):
    sender: str
    recipients: List[OdooRecipients]
    message: str = Field(max_length=SMS_CHARACTER_LIMIT)
    type: str = None
    tags: List[str] = None
    webhook_url: str = None

    _message_validator = field_validator("message")(is_gsm_7)

    class Config:
        use_enum_values = True
