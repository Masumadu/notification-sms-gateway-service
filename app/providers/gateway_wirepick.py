import xml.etree.ElementTree as ET
from typing import List

import requests
from requests import Response

from app.constants import (
    GATEWAY_SUCCESS_STATUS,
    WIRE_PICK_RESPONSE_STATUSES,
    ProviderReportStatusEnum,
    SmsRouteEnum,
)
from app.repositories import SmsProviderReportRepository, SmsProviderRepository
from app.services import RedisService
from config import settings

from .http_integration import HttpIntegration


class WirePickGateway(HttpIntegration):
    client = SmsRouteEnum.wire_pick.value.title().replace("_", "")

    def __init__(
        self,
        sms_provider_report_repository: SmsProviderReportRepository,
        sms_provider_repository: SmsProviderRepository,
        redis_service: RedisService,
    ):
        self.sms_provider_report_repository = sms_provider_report_repository
        self.base_url = settings.wire_pick_base_url
        self.username = settings.wire_pick_username
        self.password = settings.wire_pick_password
        self.redis_service = redis_service
        super().__init__(
            sms_provider_report_repository=self.sms_provider_report_repository,
            sms_provider_repository=sms_provider_repository,
            redis_service=self.redis_service,
        )

    def send_request(self, sender: str, message: str, recipients: List[dict]):
        numbers = ";".join([recipient.get("number") for recipient in recipients])
        response = requests.get(
            url=f"{self.base_url}/send",
            params={
                "client": self.username,
                "password": self.password,
                "phone": numbers,
                "text": message,
                "from": sender,
                "affiliate": "999",
            },
            timeout=15,
        )
        return response

    def response_data(self, response: Response):
        root = ET.fromstring(response.text)
        if root.find("sms"):
            return self._success(root)
        return self._error(root)

    # noinspection PyMethodMayBeStatic
    def _success(self, root_element):
        data, statuses = {}, []
        for element in root_element.findall("sms"):
            response_data = {children.tag: children.text for children in element}
            msg_status = WIRE_PICK_RESPONSE_STATUSES.get(
                response_data.get("status"), response_data.get("status")
            )
            data[response_data.get("originalphone")] = {
                "message_id": response_data.get("msgid"),
                "ack_date": response_data.get("recd_time"),
                "message_status_date": response_data.get("recd_time"),
                "message_status": self.message_status(msg_status),
                "comment": msg_status,
            }
            statuses.append(msg_status)
        return data, statuses

    # noinspection PyMethodMayBeStatic
    def _error(self, root_element):
        err = root_element.find("error")
        return {
            "message_status": ProviderReportStatusEnum.failed.value,
            err.tag: err.text,
        }, [err.tag]

    # noinspection PyMethodMayBeStatic
    def message_status(self, status):
        if status in GATEWAY_SUCCESS_STATUS:
            return ProviderReportStatusEnum.successful.value
        return ProviderReportStatusEnum.failed.value
