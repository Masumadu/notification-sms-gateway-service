import uuid

import sqlalchemy as sa

from app.core.database import Base
from app.utils import GUID

from .base_model import BaseModel


class SmsTaskModel(Base, BaseModel):
    __tablename__ = "sms_tasks"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    sms_id = sa.Column(
        GUID, sa.ForeignKey("sms_messages.id"), nullable=False, index=True
    )
    total_recipients = sa.Column(sa.Integer, nullable=False)
    status = sa.Column(sa.String, nullable=True)
