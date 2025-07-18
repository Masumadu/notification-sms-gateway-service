from app.core.repository import SQLBaseRepository
from app.models import RecipientRequestModel


class RecipientRequestRepository(SQLBaseRepository):
    model = RecipientRequestModel
    object_name = "recipient_request"
