import uuid

import sqlalchemy as sa
from sqlalchemy import select

from app.core.database import Base, get_db_session

from .base_model import BaseModel


class RecipientRequestModel(Base, BaseModel):
    __tablename__ = "sms_recipient_requests"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    recipient_id = sa.Column(sa.UUID, sa.ForeignKey("sms_recipients.id"), index=True)
    request_id = sa.Column(sa.String, nullable=True)
    is_processed = sa.Column(sa.Boolean, nullable=False, default=False)

    @classmethod
    def bulk_insert(
        cls,
        user_id: str,
        recipients: list,
        inserted_recipients: list,
        is_processed: bool,
    ):
        inserted_recipients = {
            item.get("phone"): str(item.get("id")) for item in inserted_recipients
        }
        mappings = [
            dict(
                recipient_id=str(inserted_recipients.get(recipient.get("number"))),
                request_id=recipient.get("uuid"),
                is_processed=is_processed,
                created_by=user_id,
                updated_by=user_id,
            )
            for recipient in recipients
        ]
        with get_db_session() as db_session:
            db_session.bulk_insert_mappings(cls, mappings)
            db_session.commit()

    @classmethod
    def get_processed_request(cls, request_ids: list):
        with get_db_session() as db_session:
            stmt = (
                select(cls.request_id)
                .where(cls.is_processed.is_(True))
                .where(cls.request_id.in_(request_ids))
            )
            result = db_session.execute(stmt).scalars().all()
        return result
