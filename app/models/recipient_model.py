import uuid

import sqlalchemy as sa

from app.core.database import Base, get_db_session

from .base_model import BaseModel
from .sms_batch_model import SmsBatchModel
from .sms_model import SmsModel


class RecipientModel(Base, BaseModel):
    __tablename__ = "sms_recipients"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    batch_id = sa.Column(sa.UUID, sa.ForeignKey("sms_batches.id"), index=True)
    phone = sa.Column(sa.String, nullable=False)

    @classmethod
    def bulk_insert(cls, batch_id: str, recipients: list, user_id: str, odoo=False):
        with get_db_session() as db_session:
            db_session.bulk_insert_mappings(
                RecipientModel,
                [
                    dict(
                        phone=recipient.get("number") if odoo else recipient,
                        batch_id=batch_id,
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
                .join(SmsBatchModel, SmsBatchModel.sms_id == SmsModel.id)
                .filter(SmsBatchModel.id == self.batch_id)
                .first()
            )
            return result
