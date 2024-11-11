from app.core.repository import SQLBaseRepository
from app.models import SmsRecipientModel


class SmsRecipientRepository(SQLBaseRepository):
    model = SmsRecipientModel
    object_name = "sms_recipient"
