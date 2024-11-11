from typing import List

import pinject
from loguru import logger

from app.celery_app import celery
from app.controllers import SmsPlanDiscountController, SmsPlanPriceController
from app.models import SmsPlanDiscountModel
from app.repositories import (
    SmsPlanDiscountRepository,
    SmsPlanPriceRepository,
    SmsPlanRepository,
)
from celeryconfig import task_queue_priorities

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        SmsPlanDiscountController,
        SmsPlanDiscountRepository,
        SmsPlanPriceController,
        SmsPlanPriceRepository,
        SmsPlanRepository,
    ],
)
sms_plan_discount_controller: SmsPlanDiscountController = obj_graph.provide(
    SmsPlanDiscountController
)


@celery.task(bind=True, priority=0, queue=task_queue_priorities[0])
def disable_expired_discount_task(task):
    logger.info(
        f"Task [disable_expired_discount_task, {task.request.get('id')}] received"
    )
    expired_discount: List[
        SmsPlanDiscountModel
    ] = SmsPlanDiscountModel.expired_discount()
    for discount in expired_discount:
        sms_plan_discount_controller.deactivate_discount(
            auth_user={"id": discount.created_by}, obj_id=discount.id
        )
    logger.info(f"Task [disable_expired_discount_task, {task.request.get('id')}] end")
