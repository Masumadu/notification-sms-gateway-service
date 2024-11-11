from typing import List

import requests
from requests import Response

from app.constants import ProviderReportStatusEnum, SmsRouteEnum
from app.repositories import SmsProviderReportRepository, SmsProviderRepository
from app.services import RedisService
from config import settings

from .http_integration import HttpIntegration


class SmsEagleGateway(HttpIntegration):
    client = SmsRouteEnum.sms_eagle.value.title().replace("_", "")

    def __init__(
        self,
        sms_provider_report_repository: SmsProviderReportRepository,
        sms_provider_repository: SmsProviderRepository,
        redis_service: RedisService,
    ):
        self.sms_provider_report_repository = sms_provider_report_repository
        self.base_url = settings.sms_eagle_base_url
        self.access_token = settings.sms_eagle_access_token
        self.redis_service = redis_service
        super().__init__(
            sms_provider_report_repository=self.sms_provider_report_repository,
            sms_provider_repository=sms_provider_repository,
            redis_service=self.redis_service,
        )

    def send_request(self, sender: str, message: str, recipients: List[dict]):
        numbers = ",".join([recipient.get("number") for recipient in recipients])
        response = requests.get(
            url=f"{self.base_url}/http_api/send_sms",
            params={
                "access_token": self.access_token,
                "to": numbers,
                "message": message,
                "highpriority": 9,
            },
            verify=False,
            timeout=10,
        )
        return response

    def response_data(self, response: Response):
        response_data = response.content.decode(encoding="utf-8")
        if "OK" in response:
            return self._success(response_data)
        return self._error(response_data)

    # noinspection PyMethodMayBeStatic
    def _success(self, data):
        res = data.split("=")
        message_id = res[1].strip() if len(res) > 1 else None
        return {
            "message_id": message_id,
            "message_status": ProviderReportStatusEnum.successful.value,
        }, [ProviderReportStatusEnum.successful.value]

    # noinspection PyMethodMayBeStatic
    def _error(self, data):
        return {
            "message_status": ProviderReportStatusEnum.failed.value,
            "error": data,
        }, [ProviderReportStatusEnum.failed.value]
