import uuid
from datetime import datetime
from typing import Union

from fastapi import Query
from pydantic import BaseModel, Field
from quantum_notify_auth.constants import SortOrderEnum


class SenderIdSchema(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    sender: str
    description: Union[str, None]
    is_pending: bool
    is_active: bool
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
        from_attributes = True


class AddSenderIdSchema(BaseModel):
    sender: str = Field(max_length=20)
    description: str = None


class QuerySenderIdSchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(None)
    sort_by: Union[str, None] = Query(None)
