import pinject
import pytz
from loguru import logger

from app.celery_app import celery
from app.providers import VodafoneGateway
from app.repositories import SmsProviderReportRepository
from celeryconfig import task_queue_priorities
from config import settings

from .smpp_sms_report_task import smpp_sms_report

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[VodafoneGateway, SmsProviderReportRepository],
)

vodafone: VodafoneGateway = obj_graph.provide(VodafoneGateway)
utc_timezone = pytz.utc


@celery.task(bind=True, queue=task_queue_priorities[0].name)
def vodafone_sms_report_task(task):
    logger.opt(ansi=True).info(
        f"<blue>Task[vodafone_sms_report_task | {settings.default_mail_sender} | {task.request.get('id')} | received]</blue>"  # noqa
    )
    smpp_sms_report(gateway=vodafone)
    logger.opt(ansi=True).info(
        f"<yellow>Task[vodafone_sms_report_task | {settings.default_mail_sender} | {task.request.get('id')} | done]</yellow>\n"  # noqa
    )
