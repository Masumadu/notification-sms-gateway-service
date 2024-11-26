import uuid

import sqlalchemy as sa

from app.core.database import Base

from .base_model import BaseModel


class SenderIdModel(Base, BaseModel):
    __tablename__ = "sms_sender_ids"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(sa.UUID, nullable=False, index=True)
    sender = sa.Column(sa.String, nullable=False)
    description = sa.Column(sa.String, nullable=True)
    is_pending = sa.Column(sa.Boolean, nullable=False, default=True)
    is_active = sa.Column(sa.Boolean, nullable=False, default=False)
    approved_at = sa.Column(sa.DateTime(timezone=True))
    approved_by = sa.Column(sa.UUID, nullable=True)

    __table_args__ = (sa.Index("user_sender_id_idx", "user_id", "sender", unique=True),)
