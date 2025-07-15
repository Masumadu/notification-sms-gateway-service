import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base

from .base_model import BaseModel


class SmsModel(Base, BaseModel):
    __tablename__ = "sms_messages"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(sa.UUID, nullable=False, index=True)
    sender = sa.Column(sa.String, nullable=False, index=True)
    message = sa.Column(sa.String, nullable=False)
    priority = sa.Column(sa.String, nullable=False, server_default="high")
    tags = sa.Column(JSONB)
    is_scheduled = sa.Column(sa.Boolean, nullable=False, default=False)
    scheduled_date = sa.Column(sa.DateTime(timezone=True))
    total_recipients = sa.Column(sa.Integer, nullable=False)
    require_callback = sa.Column(
        sa.Boolean, nullable=False, default=False, server_default="False"
    )
    status = sa.Column(sa.String, nullable=True)
    comment = sa.Column(sa.String, nullable=True)
    error = sa.Column(sa.String, nullable=True)
