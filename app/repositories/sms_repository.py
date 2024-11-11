from app.core.repository import SQLBaseRepository
from app.models import SmsModel


class SmsRepository(SQLBaseRepository):
    model = SmsModel
    object_name = "sms"
