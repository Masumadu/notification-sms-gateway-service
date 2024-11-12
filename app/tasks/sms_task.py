from kombu import Exchange, Queue

from app.celery_app import celery
from app.core.service_interfaces import SmsData


def sms_task(
    sms_data: SmsData,
    user_id: str,
    task_name: str,
    task_id: str,
    queue: str,
    queue_type: str = "direct",
):
    # todo: queue priority does not takes effect in RabbitMQ. Needs to be resolved
    celery.send_task(
        task_name,
        kwargs={"sms_data": sms_data, "task_id": task_id, "user_id": user_id},
        queue=Queue(
            name=queue,
            exchange=Exchange(queue, type=queue_type),
            routing_key=queue,
        ).name,
        kwargsrepr="",
    )
