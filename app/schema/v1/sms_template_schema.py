import uuid
from datetime import datetime
from typing import List, Union

from fastapi import Query
from pydantic import BaseModel, Field

from app.constants import RegularExpression, SortOrderEnum


class PlaceHolderSchema(BaseModel):
    key: str = Field(pattern=RegularExpression.placeholder.value)
    description: str
    is_sensitive: bool = Field(default=False)


class SmsTemplateSchema(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    sender_id: Union[uuid.UUID, None]
    content: str
    placeholders: Union[List[PlaceHolderSchema], None]
    tags: Union[List[str], None]
    created_by: uuid.UUID
    created_at: datetime
    updated_by: uuid.UUID
    updated_at: datetime
    is_deleted: bool
    deleted_by: Union[uuid.UUID, None]
    deleted_at: Union[datetime, None]

    class Config:
        orm_mode = True


class CreateTemplateSchema(BaseModel):
    name: str
    sender: str = None
    content: str
    placeholders: List[PlaceHolderSchema] = None
    tags: List[str] = None


class UpdateTemplateSchema(BaseModel):
    template_id: uuid.UUID
    sender: str = None
    content: str = None
    placeholders: List[PlaceHolderSchema] = None
    tags: List[str] = None


class TemplateQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(SortOrderEnum.desc)
    sort_by: Union[str, None] = Query("created_at")
