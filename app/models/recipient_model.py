import uuid
import sqlalchemy as sa
from app.utils import GUID
from .base_model import BaseModel


class RecipientModel(BaseModel):
    __tablename__ = "sms_recipients"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    phone_number = sa.Column(sa.String, nullable=False)
