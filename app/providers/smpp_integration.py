import json
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from typing import List

import smpplib.client as smpp_client
import smpplib.consts as smpp_constants
import smpplib.gsm as smpp_gsm
from fastapi.logger import logger
from loguru import logger as loguru_logger

from app.constants import (
    GATEWAY_SUCCESS_STATUS,
    PROVIDER_TRACKER,
    SMPP_RESPONSE_STATUSES,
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
    clean_delivery_receipt,
    delivery_duration,
    extract_pdu_field,
    list_of_dict_to_set,
    load_in_batches,
    parse_status_date,
    set_to_list_of_dict,
)
from config import settings


class SmppIntegration(SMSServiceInterface):
    client: str

    def __init__(
        self,
        host: str,
        port: int,
        username: str,
        password: str,
        sms_provider_report_repository: SmsProviderReportRepository,
        sms_provider_repository: SmsProviderRepository,
        redis_service: RedisService,
    ):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.sms_provider_report_repository = sms_provider_report_repository
        self.sms_provider_repository = sms_provider_repository
        self.redis_service = redis_service

    # noinspection PyMethodMayBeStatic
    def connect_to_host(self, recipients):
        client = smpp_client.Client(
            host=self.host, port=self.port, timeout=30, allow_unknown_opt_params=True
        )
        try:
            loguru_logger.info(f"EstablishingConnection({self.client})")
            client.connect()
            return self._bind_as_transceiver(client=client)
        except Exception as exc:
            self.disconnect_from_host(self._unbind_from_host(client))
            raise AppException.InternalServerException(error_message=(exc, recipients))

    # noinspection PyMethodMayBeStatic
    def disconnect_from_host(self, client):
        loguru_logger.info(f"Disconnecting({self.client})")
        client.disconnect()
        return None

    # noinspection PyMethodMayBeStatic
    def _bind_as_transceiver(self, client):
        if client.state != smpp_constants.SMPP_CLIENT_STATE_BOUND_TRX:
            loguru_logger.info(f"TransceiverBinding({self.client})")
            client.bind_transceiver(system_id=self.username, password=self.password)
        return client

    # noinspection PyMethodMayBeStatic
    def _unbind_from_host(self, client):
        if client.state not in [
            smpp_constants.SMPP_CLIENT_STATE_OPEN,
            smpp_constants.SMPP_CLIENT_STATE_CLOSED,
        ]:
            loguru_logger.info(f"Unbinding({self.client})")
            client.unbind()
        return client

    def _submit_sms(self, **kwargs):
        raise NotImplementedError

    # noinspection PyMethodMayBeStatic
    def _send_to_host(
        self,
        user_id: str,
        recipients: list,
        sender: str,
        message: str,
        report_id: str,
    ):
        success, smsc_response, retry = set(), [], 0
        client = self.connect_to_host(recipients)
        loguru_logger.info(f"MessageEncoding({self.client})")
        message_parts, _, esm_class = smpp_gsm.make_parts(message)
        for recipient in recipients:
            number = recipient.get("number")
            for msg in message_parts:
                while retry < 5:
                    try:
                        self._submit_sms(
                            client=client,
                            recipient=number,
                            sender=sender,
                            message=msg,
                            esm_class=esm_class,
                        )
                        resp = client.read_pdu()
                        loguru_logger.info(f"RequestAcknowledgement{self.client, resp}")
                        ack_date = datetime.utcnow()
                        smsc_response.append((recipient, resp, ack_date))
                        break
                    except Exception as exc:
                        loguru_logger.error(f"{self.client}Error{recipient, exc}")
                        smsc_response = self._handle_smsc_response(
                            user_id=user_id,
                            report_id=report_id,
                            smsc_response=smsc_response,
                        )
                        difference = list_of_dict_to_set(recipients) - success
                        client = self.connect_to_host(
                            recipients=set_to_list_of_dict(difference)
                        )
                        retry += 1
            success.add(tuple(sorted(recipient.items())))
        self.disconnect_from_host(client)
        return success, smsc_response

    def _handle_smsc_response(
        self, user_id: str, report_id: str, smsc_response: list, webhook_url: str = None
    ) -> list:
        loguru_logger.info(f"SuccessfulResponse{self.client, smsc_response}")
        provider_codes = self.sms_provider_repository.advance_query(
            columns=["code", "provider"]
        )
        webhook_data = defaultdict(set)
        for data in smsc_response:
            smsc_report = {}
            recipient, response, ack_date = data
            res, message_id = self._message_id(response)
            if response.command == "deliver_sm" and response.short_message:
                smsc_report = self._deliver_sm(response)
            msg_status = smsc_report.pop("message_status", SMPP_RESPONSE_STATUSES.get(1))
            provider_report = {
                "name": self.client,
                "recipient": recipient.get("number"),
                "recipient_network": self.recipient_network(
                    provider_codes, recipient.get("number")
                ),
                "acknowledged_date": str(ack_date),
                "message_id": message_id,
                "delivery_report_id": report_id,
                "created_by": user_id,
                "updated_by": user_id,
                "message_status": self.message_status(msg_status),
                "message_status_date": smsc_report.pop(
                    "message_status_date", str(datetime.now(timezone.utc))
                ),
                "comment": msg_status,
                **smsc_report,
            }
            try:
                webhook_data[OdooSmsStatusEnum.sent.value].add(recipient.get("uuid"))
                self.sms_provider_report_repository.create(provider_report)
            except AppException.BadRequestException:
                cache_provider_record(
                    id_=str(uuid.uuid4()),
                    data=provider_report,
                    redis_instance=self.redis_service,
                )
            else:
                self.save_provider_record()
        call_odoo_webhook(url=webhook_url, data=webhook_data)
        return []

    def _handle_error_response(
        self, user_id: str, report_id: str, recipients: list, error: str
    ):
        loguru_logger.info(f"ErrorResponse{self.client, error}")
        provider_codes = self.sms_provider_repository.advance_query(
            columns=["code", "provider"]
        )
        for recipient in recipients:
            provider_report = {
                "name": self.client,
                "recipient": recipient.get("number"),
                "recipient_network": self.recipient_network(
                    provider_codes, recipient.get("number")
                ),
                "message_status": ProviderReportStatusEnum.failed.value,
                "message_status_date": str(datetime.now(timezone.utc)),
                "is_final_status": True,
                "delivery_report_id": report_id,
                "error": error,
                "created_by": user_id,
                "updated_by": user_id,
            }
            try:
                self.sms_provider_report_repository.create(provider_report)
            except AppException.BadRequestException:
                cache_provider_record(
                    id_=str(uuid.uuid4()),
                    data=provider_report,
                    redis_instance=self.redis_service,
                )
            else:
                self.save_provider_record()
        return None

    # noinspection PyMethodMayBeStatic
    def message_status(self, status):
        if status in GATEWAY_SUCCESS_STATUS:
            return ProviderReportStatusEnum.successful.value
        return ProviderReportStatusEnum.failed.value

    # noinspection PyMethodMayBeStatic
    def _message_id(self, response):
        if response.command in ["submit_sm_resp", "deliver_sm", "deliver_sm_resp"]:
            field, message_id = extract_pdu_field(
                response, "message_id"
            ) or extract_pdu_field(response, "receipted_message_id")
            return response, message_id
        return response, None

    # noinspection PyMethodMayBeStatic
    def _deliver_sm(self, response):
        field, data = extract_pdu_field(pdu_=response, field="short_message")
        delivery_receipt = clean_delivery_receipt(data=data)
        ack_date = parse_status_date(delivery_receipt.get("submit_date"))
        done_date = parse_status_date(delivery_receipt.get("done_date"))
        delivery_sec = delivery_duration(ack_date=ack_date, final_date=done_date)
        return {
            "is_final_status": True,
            "message_status": SMPP_RESPONSE_STATUSES.get(
                delivery_receipt.get("stat"), delivery_receipt.get("stat")
            ),
            "message_status_date": str(done_date),
            "delivery_duration_sec": delivery_sec,
        }

    # noinspection PyMethodMayBeStatic
    def concatenate_msg(self, esm_class):
        if esm_class == smpp_constants.SMPP_MSGTYPE_DEFAULT:
            return False
        return True

    # noinspection PyMethodMayBeStatic
    def recipient_network(self, provider_codes: list, number: str):
        for code in provider_codes:
            prefix, network = code
            if number[4:6] in prefix:
                return network
        return None

    def send(self, sender: str, recipients: List[dict], message: str, **kwargs):
        total_success = set()
        user_id = kwargs.get("user_id")
        report_id = kwargs.get("delivery_report_id")
        for batch in load_in_batches(data=recipients, size=100):
            try:
                success, smsc_responses = self._send_to_host(
                    user_id=user_id,
                    sender=sender,
                    recipients=batch,
                    message=message,
                    report_id=report_id,
                )
                self._handle_smsc_response(
                    user_id=user_id,
                    report_id=report_id,
                    smsc_response=smsc_responses,
                    webhook_url=kwargs.get("webhook_url"),
                )
                total_success = total_success.union(success)
            except AppException.InternalServerException as exc:
                exception, affected_recipients = exc.error_message
                self._handle_error_response(
                    user_id=user_id,
                    report_id=report_id,
                    recipients=affected_recipients,
                    error=str(exception),
                )
                if len(affected_recipients) < len(batch):
                    total_success = total_success.union(
                        list_of_dict_to_set(batch)
                        - list_of_dict_to_set(affected_recipients)
                    )
                logger.critical(f"{self.client}Error{exception, affected_recipients})")
                difference = list_of_dict_to_set(recipients) - total_success
                return set_to_list_of_dict(difference)
        difference = list_of_dict_to_set(recipients) - total_success
        return set_to_list_of_dict(difference)

    def save_provider_record(self):
        key = f"{settings.fastapi_config}_{PROVIDER_TRACKER}"
        tracker: list = json.loads(self.redis_service.get(key) or "[]")
        total_records = 5 if len(tracker) > 5 else len(tracker)
        if tracker:
            for index in range(0, total_records):
                try:
                    self.sms_provider_report_repository.create(
                        json.loads(self.redis_service.get(tracker[index]))
                    )
                    self.redis_service.set(key, json.dumps(tracker[index + 1 :]))
                except AppException.BadRequestException:
                    break
        return None
