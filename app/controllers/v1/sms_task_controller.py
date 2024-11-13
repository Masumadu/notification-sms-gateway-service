from app.constants import SMS_TASK_BATCH_SIZE
from app.models import RecipientModel
from app.producer import publish_to_kafka
from app.repositories import SmsRepository, SmsTaskRepository
from app.utils import load_in_batches


class SmsTaskController:
    def __init__(
        self,
        sms_repository: SmsRepository,
        sms_task_repository: SmsTaskRepository,
    ):
        self.sms_repository = sms_repository
        self.sms_task_repository = sms_task_repository

    # noinspection PyMethodMayBeStatic
    def create_sms_task(self, sms_id: str, obj_data: dict):
        recipients = obj_data.get("recipients")
        user_id = obj_data.get("user_id")
        kafka_topic = f"{obj_data.get('sender')}_{obj_data.get('type')}_task".upper()
        for batch in load_in_batches(data=recipients, size=SMS_TASK_BATCH_SIZE):
            task = self.sms_task_repository.create(
                obj_in={
                    "sms_id": sms_id,
                    "total_recipients": len(batch),
                    "created_by": user_id,
                    "updated_by": user_id,
                }
            )
            RecipientModel.bulk_insert(
                str(task.id), batch, user_id, obj_data.get("odoo_format")
            )
            obj_data["task_id"] = str(task.id)
            publish_to_kafka(kafka_topic, obj_data)
            self.sms_task_repository.update_by_id(
                obj_id=task.id, obj_in={"status": "successful"}
            )
            self.sms_repository.update_by_id(
                obj_id=sms_id, obj_in={"status": "successful"}
            )
        return None
