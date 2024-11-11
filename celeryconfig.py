from celery.schedules import crontab
from kombu import Exchange, Queue

from config import settings

broker_url = f"amqp://{settings.rmq_user}:{settings.rmq_password}@{settings.rmq_server}:{settings.rmq_port}/{settings.rmq_vhost}"  # noqa
result_backend = (
    f"redis://:{settings.redis_password}@{settings.redis_server}:{settings.redis_port}"
)
broker_transport_options = {"queue_order_strategy": "priority"}
broker_connection_max_retries = 5
worker_prefetch_multiplier = 1
task_queues = [
    Queue(
        name="high_priority_sms",
        exchange=Exchange("high_priority_sms", type="direct"),
        routing_key="high_priority_sms",
        queue_arguments={"x-max-priority": 5},
    ),
    Queue(
        name="medium_priority_sms",
        exchange=Exchange("medium_priority_sms", type="direct"),
        routing_key="medium_priority_sms",
        queue_arguments={"x-max-priority": 3},
    ),
    Queue(
        name="low_priority_sms",
        exchange=Exchange("low_priority_sms", type="direct"),
        routing_key="low_priority_sms",
        queue_arguments={"x-max-priority": 0},
    ),
]
beat_schedule = {
    "airtel_tigo_sms_report_task": {
        "task": "app.tasks.airtel_tigo_sms_report_task.airtel_tigo_sms_report_task",
        "schedule": crontab(minute="*/5"),
    },
}
task_queue_priorities = list(task_queues)
