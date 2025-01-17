from app.constants import KAFKA_RECOVERY_QUEUE, SMS_BATCH_SIZE, SMS_BATCH_TOPIC
from app.core.exceptions import AppException
from app.models import RecipientModel
from app.producer import KafkaPublisher
from app.repositories import SmsBatchRepository, SmsRepository
from app.utils import alphanumeric_string, load_in_batches


class SmsBatchController:
    def __init__(
        self,
        sms_repository: SmsRepository,
        sms_batch_repository: SmsBatchRepository,
    ):
        self.sms_repository = sms_repository
        self.sms_batch_repository = sms_batch_repository

    # noinspection PyMethodMayBeStatic
    def create_sms_batch(self, obj_data: dict, metadata: dict):
        from app.tasks import publish_to_rabbitmq

        recipients = obj_data.get("recipients")
        user_id = obj_data.get("user_id")
        kafka_sender = alphanumeric_string(obj_data.get("trade_name"))
        kafka_topic = SMS_BATCH_TOPIC.format(
            f"{kafka_sender}_{obj_data.get('type')}"
        ).upper()
        for batch in load_in_batches(data=recipients, size=SMS_BATCH_SIZE):
            result = self.sms_batch_repository.create(
                obj_in={
                    "sms_id": obj_data.get("sms_id"),
                    "total_recipients": len(batch),
                    "created_by": user_id,
                    "updated_by": user_id,
                }
            )
            RecipientModel.bulk_insert(
                batch_id=str(result.id),
                recipients=batch,
                user_id=user_id,
                odoo=obj_data.get("odoo"),
            )
            task = {
                "data": {
                    "user_id": user_id,
                    "sms_id": obj_data.get("sms_id"),
                    "batch_id": str(result.id),
                    "sender": obj_data.get("sender"),
                    "recipients": batch,
                    "message": obj_data.get("message"),
                    "type": obj_data.get("type"),
                    "priority": obj_data.get("priority"),
                    "webhook_url": obj_data.get("webhook_url"),
                },
                "metadata": {
                    "topic": kafka_topic,
                    "queue": metadata.get("queue"),
                    "retry": metadata.get("retry"),
                },
            }
            try:
                KafkaPublisher.publish_to_kafka(kafka_topic, task)
            except AppException.BadRequestException:
                publish_to_rabbitmq(queue=KAFKA_RECOVERY_QUEUE, data=task)
            self.sms_batch_repository.update_by_id(
                obj_id=result.id, obj_in={"status": "successful"}
            )
            self.sms_repository.update_by_id(
                obj_id=obj_data.get("sms_id"), obj_in={"status": "successful"}
            )
        return None
