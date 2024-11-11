import pinject
from loguru import logger

from app.celery_app import celery
from app.core.service_interfaces import SmsData
from app.providers import (
    AirtelTigoGateway,
    NpontuGateway,
    SmsEagleGateway,
    VodafoneGateway,
    WirePickGateway,
)
from app.repositories import (
    SmsDeliveryReportRepository,
    SmsProviderReportRepository,
    SmsProviderRepository,
)
from app.services import RedisService, SmsService
from celeryconfig import task_queue_priorities
from config import settings

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        SmsService,
        SmsDeliveryReportRepository,
        SmsEagleGateway,
        AirtelTigoGateway,
        VodafoneGateway,
        WirePickGateway,
        NpontuGateway,
        SmsProviderReportRepository,
        SmsProviderRepository,
        RedisService,
    ],
)
sms_service: SmsService = obj_graph.provide(SmsService)


@celery.task
def error_handler(request, exc, traceback):
    logger.error(f"Task {request.id} raised exception: {exc}\n{traceback}")


def send_sms_task(task, sms_data: SmsData, delivery_report_id: str, user_id: str):
    logger.info(
        f"Task [{settings.default_mail_sender} | send_sms_task | {delivery_report_id} | received]"  # noqa
    )
    if failure := sms_service.send_sms(  # noqa
        data=sms_data, delivery_report_id=delivery_report_id, user_id=user_id
    ):
        logger.error(
            f"Task [{settings.default_mail_sender} | send_sms_task | {delivery_report_id} | failed]\n"  # noqa
        )
    else:
        logger.info(
            f"Task [{settings.default_mail_sender} | send_sms_task | {delivery_report_id} | successful]\n"  # noqa
        )


high_priority_sms = celery.task(bind=True, queue=task_queue_priorities[0].name)(
    send_sms_task
)

medium_priority_sms = celery.task(bind=True, queue=task_queue_priorities[1].name)(
    send_sms_task
)

low_priority_sms = celery.task(bind=True, queue=task_queue_priorities[2].name)(
    send_sms_task
)
