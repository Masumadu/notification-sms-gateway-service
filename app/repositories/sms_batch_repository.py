from app.core.repository import SQLBaseRepository
from app.models import SmsBatchModel


class SmsBatchRepository(SQLBaseRepository):
    model = SmsBatchModel
    object_name = "sms_batch"
