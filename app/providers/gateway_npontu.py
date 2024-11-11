from datetime import datetime
from typing import List

import requests
from requests import Response

from app.constants import (
    NPONTU_RESPONSE_STATUSES,
    ProviderReportStatusEnum,
    SmsRouteEnum,
)
from app.repositories import SmsProviderReportRepository, SmsProviderRepository
from app.services import RedisService
from config import settings

from .http_integration import HttpIntegration


class NpontuGateway(HttpIntegration):
    client = SmsRouteEnum.npontu.value.title().replace("_", "")

    def __init__(
        self,
        sms_provider_report_repository: SmsProviderReportRepository,
        sms_provider_repository: SmsProviderRepository,
        redis_service: RedisService,
    ):
        self.sms_provider_report_repository = sms_provider_report_repository
        self.redis_service = redis_service
        self.base_url = settings.npontu_base_url
        self.username = settings.npontu_username
        self.password = settings.npontu_password
        super().__init__(
            sms_provider_report_repository=self.sms_provider_report_repository,
            sms_provider_repository=sms_provider_repository,
            redis_service=self.redis_service,
        )

    def send_request(self, sender: str, message: str, recipients: List[dict]):
        numbers = ",".join([recipient.get("number") for recipient in recipients])
        response = requests.post(
            url=self.base_url,
            json={
                "username": self.username,
                "password": self.password,
                "destination": numbers,
                "message": message,
                "source": sender,
            },
            timeout=15,
        )
        return response

    def response_data(self, response: Response):
        data = response.json()
        status = NPONTU_RESPONSE_STATUSES.get(data.get("code"))
        if data.get("code") == 0:
            report = self._success()
        else:
            report = self._error(data)
        return report, [status]

    # noinspection PyMethodMayBeStatic
    def _success(self):
        return {
            "message_status": ProviderReportStatusEnum.successful.value,
            "ack_date": str(datetime.utcnow()),
            "message_status_date": str(datetime.utcnow()),
        }

    # noinspection PyMethodMayBeStatic
    def _error(self, data):
        return {
            "message_status": ProviderReportStatusEnum.failed.value,
            "error": data.get("message"),
        }
