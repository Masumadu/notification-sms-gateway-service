import datetime
import json
import uuid
from collections import defaultdict

from fastapi.logger import logger
from loguru import logger as loguru_logger

from app.constants import (
    DEVELOPMENT_ENVIRONMENT,
    UAT_ENVIRONMENT,
    OdooSmsStatusEnum,
    SmsDeliveryStatusEnum,
)
from app.core.exceptions import AppException
from app.core.service_interfaces import SMSServiceInterface
from app.models import SmsProviderModel, SmsProviderReportModel
from app.repositories import SmsDeliveryReportRepository
from app.services import RedisService
from app.utils import (
    cache_delivery_record,
    call_odoo_webhook,
    list_of_dict_to_set,
    set_to_list_of_dict,
)
from config import settings


class SmsService:
    def __init__(
        self,
        sms_delivery_report_repository: SmsDeliveryReportRepository,
        sms_eagle_gateway: SMSServiceInterface,
        airtel_tigo_gateway: SMSServiceInterface,
        vodafone_gateway: SMSServiceInterface,
        wire_pick_gateway: SMSServiceInterface,
        npontu_gateway: SMSServiceInterface,
        redis_service: RedisService,
    ):
        self.sms_eagle_gateway = sms_eagle_gateway
        self.airtel_tigo_gateway = airtel_tigo_gateway
        self.vodafone_gateway = vodafone_gateway
        self.wire_pick_gateway = wire_pick_gateway
        self.npontu_gateway = npontu_gateway
        self.sms_delivery_report_repository = sms_delivery_report_repository
        self.redis_service = redis_service

    def send_sms(self, data: dict, delivery_report_id: str, user_id: str):
        total_failed_recipients, webhook_data = [], defaultdict(set)
        grouped_recipients = self.load_routes(
            recipients=data.get("recipients"),
            msg_type=data.get("msg_type"),
            msg=data.get("message"),
        )
        for recipients in grouped_recipients:
            failed_recipients = []
            recipient_data, routes = recipients
            for route in routes:
                total_recipients_for_route = set_to_list_of_dict(
                    list_of_dict_to_set(failed_recipients).union(
                        list_of_dict_to_set(recipient_data)
                    )
                )
                failed_recipients = getattr(self, route)(
                    sender=data.get("sender"),
                    message=data.get("message"),
                    recipients=total_recipients_for_route,
                    delivery_report_id=delivery_report_id,
                    user_id=user_id,
                    webhook_url=data.get("webhook_url"),
                )
                if failed_recipients:
                    webhook_data[OdooSmsStatusEnum.server_error.value].update(
                        {recipient.get("uuid") for recipient in failed_recipients}
                    )
                else:
                    break
            total_failed_recipients += failed_recipients
        self._update_delivery_report(
            delivery_report_id=delivery_report_id,
            obj_data={"failure": len(total_failed_recipients)},
        )
        call_odoo_webhook(url=data.get("webhook_url"), data=webhook_data)
        return total_failed_recipients

    # noinspection PyMethodMayBeStatic
    def load_routes(self, recipients, msg, msg_type):
        return SmsProviderModel.recipients_routes(
            recipients=recipients, msg_type=msg_type, msg=msg
        )

    def vodafone(self, **kwargs):
        return self._send_request(gateway=self.vodafone_gateway, **kwargs)

    def mtn(self, **kwargs):
        return self._send_request(gateway=self.airtel_tigo_gateway, **kwargs)

    def airtel_tigo(self, **kwargs):
        return self._send_request(gateway=self.airtel_tigo_gateway, **kwargs)

    def wire_pick(self, **kwargs):
        return self._send_request(gateway=self.wire_pick_gateway, **kwargs)

    def npontu(self, **kwargs):
        return self._send_request(gateway=self.npontu_gateway, **kwargs)

    def sms_eagle(self, **kwargs):
        return self._send_request(gateway=self.sms_eagle_gateway, **kwargs)

    def _send_request(self, gateway: SMSServiceInterface, **kwargs):
        recipients = kwargs.get("recipients")
        if not self._monthly_threshold_reached(
            client=gateway.client, recipients=recipients
        ):
            failed_recipients: list = gateway.send(
                user_id=kwargs.get("user_id"),
                sender=kwargs.get("sender"),
                recipients=recipients,
                message=kwargs.get("message"),
                delivery_report_id=kwargs.get("delivery_report_id"),
                webhook_url=kwargs.get("webhook_url"),
            )
            return failed_recipients
        return recipients

    def _update_delivery_report(self, delivery_report_id: str, obj_data: dict):
        try:
            report = self.sms_delivery_report_repository.find_by_id(
                obj_id=delivery_report_id
            )
            self.sms_delivery_report_repository.update_by_id(
                obj_id=delivery_report_id,
                obj_in={
                    "provider": obj_data.get("client"),
                    "status": self.handle_delivery_status(
                        total_recipients=report.total_recipients,
                        failed_recipients=obj_data.get("failure"),
                    ),
                    "failure_count": obj_data.get("failure"),
                    "success_count": report.total_recipients - obj_data.get("failure"),
                    "date_sent": datetime.datetime.now(datetime.timezone.utc),
                },
            )
        except AppException.NotFoundException as exc:
            cache_data = self.redis_service.get(delivery_report_id)
            if cache_data:
                cache_data = json.loads(cache_data)
                cache_data.update(
                    {
                        "status": self.handle_delivery_status(
                            total_recipients=cache_data.get("total_recipients"),
                            failed_recipients=obj_data.get("failure"),
                        ).value,
                        "failure_count": obj_data.get("failure"),
                        "success_count": (
                            cache_data.get("total_recipients") - obj_data.get("failure")
                        ),
                        "date_sent": str(datetime.datetime.now(datetime.timezone.utc)),
                    }
                )
                self.redis_service.set(delivery_report_id, json.dumps(cache_data))
            else:
                loguru_logger.warning(f"DeliveryReportUpdateError({exc})")
        except AppException.BadRequestException as exc:
            loguru_logger.warning(f"DataBaseWriteError({exc})")

    def _news_delivery_report(self, old_report_id: str):
        try:
            old_report = self.sms_delivery_report_repository.find_by_id(
                obj_id=old_report_id
            )
        except AppException.NotFoundException as exc:
            cache_data = self.redis_service.get(old_report_id)
            if cache_data:
                cache_data = json.loads(cache_data)
                data = {
                    "sms_id": cache_data.get("sms_id"),
                    "sms_type": cache_data.get("sms_type"),
                    "total_recipients": cache_data.get("total_recipients"),
                }
                delivery_id = cache_delivery_record(
                    id_=str(uuid.uuid4()),
                    user_id=cache_data.get("created_by"),
                    data=data,
                    redis_instance=self.redis_service,
                )
            else:
                raise exc
        else:
            try:
                result = self.sms_delivery_report_repository.create(
                    obj_in={
                        "sms_id": old_report.sms_id,
                        "sms_type": old_report.sms_type,
                        "total_recipients": old_report.failure_count,
                        "created_by": old_report.created_by,
                        "updated_by": old_report.updated_by,
                    }
                )
                delivery_id = str(result.id)
            except AppException.BadRequestException:
                data = {
                    "sms_id": str(old_report.sms_id),
                    "sms_type": old_report.sms_type.value,
                    "total_recipients": old_report.failure_count,
                }
                delivery_id = cache_delivery_record(
                    id_=str(uuid.uuid4()),
                    user_id=str(old_report.created_by),
                    data=data,
                    redis_instance=self.redis_service,
                )
        return delivery_id

    # noinspection PyMethodMayBeStatic
    def _monthly_threshold_reached(self, client, recipients: list):
        if (
            settings.fastapi_config in [DEVELOPMENT_ENVIRONMENT, UAT_ENVIRONMENT]
            and client != self.sms_eagle_gateway.client
        ):
            total_monthly_messages = SmsProviderReportModel.monthly_messages(client)
            if total_monthly_messages >= settings.monthly_allowable_sms:
                logger.critical(
                    f"MonthlyThresholdError{client, total_monthly_messages, recipients}"
                )
                return recipients
        return None

    # noinspection PyMethodMayBeStatic
    def handle_delivery_status(self, total_recipients: int, failed_recipients: int):
        if not failed_recipients:
            return SmsDeliveryStatusEnum.sent_to_provider
        if failed_recipients < total_recipients:
            return SmsDeliveryStatusEnum.part_sent_to_provider
        return SmsDeliveryStatusEnum.not_sent_to_provider
