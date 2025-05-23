import uuid
from datetime import date as ddate
from datetime import datetime
from typing import List, Literal, Optional, Union

from fastapi import Query
from pydantic import BaseModel, Field
from pydantic.functional_validators import BeforeValidator, field_validator
<<<<<<< HEAD
from quantum_notify_auth.constants import SMS_CHARACTER_LIMIT, SortOrderEnum
from quantum_notify_auth.utils import format_phone_intl, is_gsm_7
from typing_extensions import Annotated
=======
from quantum_notify_auth.constants import SortOrderEnum
from quantum_notify_auth.utils import format_phone_intl, is_gsm_7
from typing_extensions import Annotated
from quantum_notify_auth.utils.validators import validate_sms_character_limit
>>>>>>> 59341c4 (feature:)


class SmsQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    date: Union[ddate, None] = Query(None)
    min_date: Union[ddate, None] = Query(None)
    max_date: Union[ddate, None] = Query(None)
    date_column: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(SortOrderEnum.desc)
    sort_by: Union[str, None] = Query("created_at")


class SmsSchema(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    sender: str
    message: str
    priority: str
    tags: Union[List[str], None]
    require_callback: bool
    is_scheduled: bool
    scheduled_date: Union[datetime, None]
    total_recipients: int
    status: Union[str, None]
    created_at: datetime
    created_by: str
    updated_at: datetime
    updated_by: str
    is_deleted: bool
    deleted_by: Optional[str]
    deleted_at: Optional[datetime]

    class Config:
        orm_mode = True


class SendSmsSchema(BaseModel):
    sender: str
    recipients: List[Annotated[str, BeforeValidator(format_phone_intl)]]
    message: List[Annotated[str, BeforeValidator(validate_sms_character_limit)]]
    priority: Literal["low", "high"]
    tags: List[str] = None
    webhook_url: str = None

    _message_validator = field_validator("message")(is_gsm_7)

    class Config:
        use_enum_values = True


class OdooRecipients(BaseModel):
    uuid: str
    number: Annotated[str, BeforeValidator(format_phone_intl)]


class SendOdooSmsSchema(SendSmsSchema):
    recipients: List[OdooRecipients]


class SmsResponseSchema(BaseModel):
    id: uuid.UUID
    is_success: bool


class SmsBatchSchema(BaseModel):
    id: uuid.UUID
    sms_id: uuid.UUID
    total_recipients: int
    status: Union[str, None]
    created_at: datetime
    created_by: str
    updated_at: datetime
    updated_by: str
    is_deleted: bool
    deleted_by: Optional[str]
    deleted_at: Optional[datetime]

    class Config:
        orm_mode = True


class RecipientSchema(BaseModel):
    id: uuid.UUID
    batch_id: uuid.UUID
    phone: str
    created_at: datetime
    created_by: str
    updated_at: datetime
    updated_by: str
    is_deleted: bool
    deleted_by: Optional[str]
    deleted_at: Optional[datetime]

    class Config:
        orm_mode = True


class RecipientSmsSchema(BaseModel):
    id: uuid.UUID
    phone: str
    sms: Union[SmsSchema, None]
    created_at: datetime
    created_by: str
    updated_at: datetime
    updated_by: str
    is_deleted: bool
    deleted_by: Optional[str]
    deleted_at: Optional[datetime]

    class Config:
        orm_mode = True
