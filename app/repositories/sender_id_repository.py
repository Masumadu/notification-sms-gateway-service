from app.core.repository import SQLBaseRepository
from app.models import SenderIdModel


class SenderIdRepository(SQLBaseRepository):
    model = SenderIdModel
    object_name = "sender_id"
