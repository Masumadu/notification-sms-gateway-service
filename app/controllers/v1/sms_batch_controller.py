from quantum_notify_auth.constants import KAFKA_RECOVERY_QUEUE, SMS_BATCH_SIZE
from quantum_notify_auth.exceptions import AppException
from quantum_notify_auth.utils import load_in_batches

from app.models import RecipientModel, RecipientRequestModel
from app.producer import KafkaPublisher
from app.repositories import SmsBatchRepository, SmsRepository


class SmsBatchController:
    def __init__(
        self,
        sms_repository: SmsRepository,
        sms_batch_repository: SmsBatchRepository,
    ):
        self.sms_repository = sms_repository
        self.sms_batch_repository = sms_batch_repository

    # noinspection PyMethodMayBeStatic
    def create_sms_batch(self, obj_data: dict):
        from app.tasks import send_to_recovery_queue

        recipients = obj_data.get("recipients")
        user_id = obj_data.get("user_id")
        kafka_topic = obj_data.get("priority").upper()
        batch_statuses = []
        print(SMS_BATCH_SIZE)
        for batch in load_in_batches(data=recipients, size=SMS_BATCH_SIZE):
            print("in here")
            result = self.sms_batch_repository.create(
                obj_in={
                    "sms_id": obj_data.get("sms_id"),
                    "total_recipients": len(batch),
                    "created_by": user_id,
                    "updated_by": user_id,
                }
            )
            inserted_recipients = RecipientModel.bulk_insert(
                batch_id=str(result.id),
                recipients=batch,
                user_id=user_id,
                odoo=obj_data.get("odoo"),
            )
            message = {
                "data": {
                    "user_id": user_id,
                    "sms_id": obj_data.get("sms_id"),
                    "batch_id": str(result.id),
                    "sender": obj_data.get("sender"),
                    "recipients": batch,
                    "message": obj_data.get("message"),
                    "priority": obj_data.get("priority"),
                    "webhook_url": obj_data.get("webhook_url"),
                },
                "metadata": {"topic": kafka_topic},
            }
            try:
                KafkaPublisher.publish_to_kafka(kafka_topic, message)
                batch_status = self.sms_batch_repository.update_by_id(
                    obj_id=result.id, obj_in={"status": "successful"}
                )
                if obj_data.get("odoo"):
                    RecipientRequestModel.bulk_insert(
                        user_id=user_id,
                        recipients=batch,
                        inserted_recipients=inserted_recipients,
                        is_processed=True,
                    )
            except AppException.BadRequestException as exc:
                message["metadata"] = {"topic": "BULK_REQUEST"}
                send_to_recovery_queue(data=message, queue=KAFKA_RECOVERY_QUEUE)
                batch_status = self.sms_batch_repository.update_by_id(
                    obj_id=result.id,
                    obj_in={
                        "status": "failed",
                        "error": str(exc),
                        "comment": "sent_to_recovery_queue",
                    },
                )
            batch_statuses.append(batch_status.status)
        self.sms_repository.update_by_id(
            obj_id=obj_data.get("sms_id"),
            obj_in={"status": self.get_sms_status(batch_statuses)},
        )
        return None

    def get_sms_status(self, batch_statuses: list):
        if all(status == "successful" for status in batch_statuses):
            sms_status = "successful"
        elif all(status == "failed" for status in batch_statuses):
            sms_status = "failed"
        else:
            sms_status = "partial"
        return sms_status
