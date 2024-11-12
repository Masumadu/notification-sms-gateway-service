from amqp import exceptions as amqp_exc
from kombu import exceptions as kombu_exc

from app.constants import SMS_TASK_BATCH_SIZE
from app.core.exceptions import AppException
from app.models import RecipientModel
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
        from app.tasks import sms_task

        recipients = obj_data.get("recipients")
        user_id = obj_data.get("user_id")
        for batch in load_in_batches(data=recipients, size=SMS_TASK_BATCH_SIZE):
            try:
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
                sms_task(
                    sms_data={
                        "sender": obj_data.get("sender"),
                        "recipients": batch,
                        "message": obj_data.get("message"),
                        "type": obj_data.get("type"),
                        "webhook_url": obj_data.get("webhook_url"),
                        "odoo_format": obj_data.get("odoo_format"),
                        "user_id": user_id,
                        "task_id": str(task.id),
                    },
                    queue=obj_data.get("queue_name"),
                )
                self.sms_task_repository.update_by_id(
                    obj_id=task.id, obj_in={"status": "successful"}
                )
                self.sms_repository.update_by_id(
                    obj_id=sms_id, obj_in={"status": "successful"}
                )
            except (kombu_exc.KombuError, amqp_exc.AMQPError) as exc:
                raise AppException.InternalServerException(
                    error_message=f"CeleryBrokerError({exc})",
                    context=f"CeleryBrokerError({exc})",
                )
        return None
