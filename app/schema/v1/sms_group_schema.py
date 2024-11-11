import uuid
from datetime import datetime
from typing import Optional, Union

from fastapi import Query
from pydantic import BaseModel

from app.constants import SortOrderEnum


class GroupSchema(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    description: Optional[str]
    created_by: uuid.UUID
    created_at: datetime
    updated_by: uuid.UUID
    updated_at: datetime
    is_deleted: bool
    deleted_by: Optional[uuid.UUID]
    deleted_at: Optional[datetime]

    class Config:
        orm_mode = True


class CreateGroupSchema(BaseModel):
    name: str
    description: str = None


class UpdateGroupSchema(BaseModel):
    group_id: uuid.UUID
    name: str = None
    description: str = None


class GroupQuerySchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(SortOrderEnum.desc)
    sort_by: Union[str, None] = Query("created_at")
