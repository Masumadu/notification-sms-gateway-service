import uuid
from collections import defaultdict
from typing import List

from fastapi import status
from fastapi.logger import logger
from loguru import logger as loguru_logger
from requests import Response
from requests.exceptions import RequestException

from app.constants import (
    GATEWAY_SUCCESS_STATUS,
    OdooSmsStatusEnum,
    ProviderReportStatusEnum,
)
from app.core.exceptions import AppException
from app.core.service_interfaces import SMSServiceInterface
from app.repositories import SmsProviderReportRepository, SmsProviderRepository
from app.services import RedisService
from app.utils import (
    cache_provider_record,
    call_odoo_webhook,
    list_of_dict_to_set,
    load_in_batches,
    set_to_list_of_dict,
)


class HttpIntegration(SMSServiceInterface):
    client: str

    def __init__(
        self,
        sms_provider_report_repository: SmsProviderReportRepository,
        sms_provider_repository: SmsProviderRepository,
        redis_service: RedisService,
    ):
        self.sms_provider_report_repository = sms_provider_report_repository
        self.sms_provider_repository = sms_provider_repository
        self.redis_service = redis_service

    def send(self, sender: str, recipients: List[dict], message: str, **kwargs):
        success = set()
        for batch in load_in_batches(data=recipients, size=100):
            try:
                loguru_logger.info(f"SmsDispatch({self.client})")
                response = self.send_request(
                    sender=sender, message=message, recipients=batch
                )
                if self._handle_response(
                    user_id=kwargs.get("user_id"),
                    report_id=kwargs.get("delivery_report_id"),
                    recipients=batch,
                    response=response,
                    webhook_url=kwargs.get("webhook_url"),
                ):
                    success = success.union(list_of_dict_to_set(batch))
                    loguru_logger.success(f"SmsDispatchSuccessful({self.client})")
                else:
                    loguru_logger.error(f"SmsDispatchError({self.client})")
            except RequestException as exc:
                logger.critical(f"{self.client}Error{exc, batch})")
                self._error_response(
                    report_id=kwargs.get("delivery_report_id"),
                    recipients=batch,
                    error=str(exc),
                    user_id=kwargs.get("user_id"),
                )
        return set_to_list_of_dict(list_of_dict_to_set(recipients) - success)

    # noinspection PyMethodMayBeStatic
    def send_request(self, sender: str, message: str, recipients: List[dict]):
        raise NotImplementedError

    def response_data(self, response: Response):
        raise NotImplementedError

    def _handle_response(
        self,
        user_id: str,
        report_id: str,
        recipients: list,
        response: Response,
        webhook_url: str,
    ):
        loguru_logger.info(f"SmsDispatchResponse{self.client, recipients}")
        if response.status_code == status.HTTP_200_OK:
            result = self._success_response(
                user_id=user_id,
                report_id=report_id,
                recipients=recipients,
                response=self.response_data(response),
                webhook_url=webhook_url,
            )
        else:
            result = self._error_response(
                user_id=user_id,
                report_id=report_id,
                recipients=recipients,
                error=response.text,
            )
        return result

    def _success_response(
        self,
        user_id: str,
        report_id: str,
        recipients: list,
        response: tuple,
        webhook_url: str,
    ):
        response_data, statuses = response
        webhook_data = self.add_report(
            recipients=recipients,
            response_data=response_data,
            report_data={
                "user_id": user_id,
                "report_id": report_id,
                "webhook_status": OdooSmsStatusEnum.sent.value,
            },
        )
        call_odoo_webhook(url=webhook_url, data=webhook_data)
        return all(status_ in GATEWAY_SUCCESS_STATUS for status_ in statuses)

    def _error_response(
        self,
        user_id: str,
        report_id: str,
        recipients: list,
        error: str,
    ):
        self.add_report(
            recipients=recipients,
            response_data={
                "message_status": ProviderReportStatusEnum.failed.value,
                "error": error,
            },
            report_data={
                "user_id": user_id,
                "report_id": report_id,
                "webhook_status": OdooSmsStatusEnum.server_error.value,
            },
        )
        return False

    def add_report(self, recipients: list, response_data: dict, report_data: dict):
        webhook_data = defaultdict(set)
        provider_codes = self.sms_provider_repository.advance_query(
            columns=["code", "provider"]
        )
        for recipient in recipients:
            number = recipient.get("number")
            response = response_data.get(number) or response_data
            provider_report = {
                "name": self.client,
                "recipient": number,
                "recipient_network": self.recipient_network(provider_codes, number),
                "acknowledged_date": response.get("ack_date"),
                "message_id": response.get("message_id"),
                "message_status": response.get("message_status"),
                "message_status_date": response.get("message_status_date"),
                "delivery_report_id": report_data.get("report_id"),
                "comment": response.get("comment"),
                "error": response.get("error"),
                "is_final_status": True,
                "created_by": report_data.get("user_id"),
            }
            webhook_data[report_data.get("webhook_status")].add(recipient.get("uuid"))
            try:
                self.sms_provider_report_repository.create(provider_report)
            except AppException.BadRequestException:
                cache_provider_record(
                    id_=str(uuid.uuid4()),
                    data=provider_report,
                    redis_instance=self.redis_service,
                )
        return webhook_data

    # noinspection PyMethodMayBeStatic
    def recipient_network(self, provider_codes: list, number: str):
        for code in provider_codes:
            prefix, network = code
            if number[4:6] in prefix:
                return network
        return None
