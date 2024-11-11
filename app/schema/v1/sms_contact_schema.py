import uuid
from datetime import datetime
from typing import Optional, Union

from fastapi import Query
from pydantic import BaseModel
from pydantic.functional_validators import BeforeValidator
from typing_extensions import Annotated

from app.constants import SortOrderEnum
from app.utils import validate_phone_number


class ContactSchema(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    group_id: uuid.UUID
    first_name: str
    last_name: str
    phone: str
    created_by: uuid.UUID
    created_at: datetime
    updated_by: uuid.UUID
    updated_at: datetime
    is_deleted: Optional[bool]
    deleted_by: Optional[uuid.UUID]
    deleted_at: Optional[datetime]

    class Config:
        orm_mode = True


class CreateContactSchema(BaseModel):
    group_id: uuid.UUID
    first_name: str
    last_name: str
    phone: Annotated[str, BeforeValidator(validate_phone_number)]


class UpdateContactSchema(BaseModel):
    contact_id: uuid.UUID
    first_name: str = None
    last_name: str = None
    phone: Annotated[str, BeforeValidator(validate_phone_number)] = None


class ContactQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(SortOrderEnum.desc)
    sort_by: Union[str, None] = Query("created_at")
