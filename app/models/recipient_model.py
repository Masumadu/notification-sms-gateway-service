import uuid

import sqlalchemy as sa

from app.core.database import Base, get_db_session
from app.utils import GUID

from .base_model import BaseModel
from .sms_model import SmsModel
from .sms_task_model import SmsTaskModel


class RecipientModel(Base, BaseModel):
    __tablename__ = "recipients"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    task_id = sa.Column(GUID, sa.ForeignKey("sms_tasks.id"), index=True)
    phone_number = sa.Column(sa.String, nullable=False)

    @classmethod
    def bulk_insert(cls, task_id: str, recipients: list, user_id: str, odoo=False):
        with get_db_session() as db_session:
            db_session.bulk_insert_mappings(
                RecipientModel,
                [
                    dict(
                        phone_number=recipient.get("number") if odoo else recipient,
                        task_id=task_id,
                        created_by=user_id,
                        updated_by=user_id,
                    )
                    for recipient in recipients
                ],
            )
            db_session.commit()

    @property
    def message(self):
        with get_db_session() as db_session:
            result = (
                db_session.query(SmsModel)
                .join(SmsTaskModel, SmsTaskModel.sms_id == SmsModel.id)
                .filter(SmsTaskModel.id == self.task_id)
                .first()
            )
            return result
