import uuid

import sqlalchemy as sa
from app.utils import GUID
from .base_model import BaseModel


class SmsRecipientModel(BaseModel):
    __tablename__ = "sms_recipients"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    sms_id = sa.Column(GUID, sa.ForeignKey("sms_messages.id"), index=True)
    recipient_id = sa.Column(GUID, sa.ForeignKey("sms_recipients.id"), index=True)
