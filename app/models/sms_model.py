import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
from app.utils import GUID

from .base_model import BaseModel


class SmsModel(BaseModel):
    __tablename__ = "sms_messages"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(GUID, nullable=False, index=True)
    recipient_id = sa.Column(
        GUID,
        sa.ForeignKey("sms_recipients.id"),
        nullable=False,
        unique=True,
        index=True,
    )
    sender = sa.Column(sa.String, nullable=False, index=True)
    message = sa.Column(sa.String, nullable=False)
    type = sa.Column(sa.String, nullable=False)
    tags = sa.Column(JSONB)
    is_scheduled = sa.Column(sa.Boolean, nullable=False, default=False)
    scheduled_date = sa.Column(sa.DateTime(timezone=True))
    total_recipients = sa.Column(sa.Integer, nullable=False)
    status = sa.Column(sa.String, nullable=False)

