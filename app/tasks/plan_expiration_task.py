from loguru import logger

from app.celery_app import celery
from app.models import SmsPlanModel
from celeryconfig import task_queue_priorities


@celery.task(bind=True, priority=0, queue=task_queue_priorities[0])
def disable_expired_plan_task(task):
    logger.info(f"Task [disable_expired_plan_task, {task.request.get('id')}] received")
    SmsPlanModel.disable_expired_plan()
    logger.info(f"Task [disable_expired_plan_task, {task.request.get('id')}] end")
