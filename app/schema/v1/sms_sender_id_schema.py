import uuid
from datetime import datetime
from typing import Union

from fastapi import Query
from pydantic import BaseModel, Field

from app.constants import SenderIdStatusEnum, SortOrderEnum


class SenderIdSchema(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    sender: str
    description: Union[str, None]
    status: SenderIdStatusEnum
    approved_at: Union[datetime, None]
    approved_by: Union[uuid.UUID, None]
    created_by: uuid.UUID
    created_at: datetime
    updated_by: uuid.UUID
    updated_at: datetime
    is_deleted: bool
    deleted_by: Union[uuid.UUID, None]
    deleted_at: Union[datetime, None]

    class Config:
        orm_mode = True


class CreateSenderIdSchema(BaseModel):
    sender: str = Field(max_length=20)
    description: str = None


class SenderIdQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(None)
    sort_by: Union[str, None] = Query(None)
