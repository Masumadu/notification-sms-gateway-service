from loguru import logger

from app.celery_app import celery
from app.models import SmsPlanSubscriptionModel
from celeryconfig import task_queue_priorities


@celery.task(bind=True, priority=0, queue=task_queue_priorities[0])
def disable_expired_subscription_task(task):
    logger.info(
        f"Task [disable_expired_subscription_task, {task.request.get('id')}] received"
    )
    SmsPlanSubscriptionModel.disable_expired_subscription()
    logger.info(
        f"Task [disable_expired_subscription_task, {task.request.get('id')}] end"
    )
