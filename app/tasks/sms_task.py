from kombu import Exchange, Queue

from app.celery_app import celery


def sms_task(
    sms_data: dict,
    queue: str,
    queue_type: str = "direct",
    task_name: str = "send_sms_task",
):
    # todo: queue priority does not takes effect in RabbitMQ. Needs to be resolved
    celery.send_task(
        task_name,
        kwargs={"sms_data": sms_data},
        queue=Queue(
            name=queue,
            exchange=Exchange(queue, type=queue_type),
            routing_key=queue,
        ).name,
        kwargsrepr="",
    )
