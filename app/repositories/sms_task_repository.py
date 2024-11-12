from app.core.repository import SQLBaseRepository
from app.models import SmsTaskModel


class SmsTaskRepository(SQLBaseRepository):
    model = SmsTaskModel
    object_name = "sms_task"
