import json
import threading
import uuid
from collections import defaultdict
from datetime import datetime
from typing import List, Union

import smpplib.client as smpp_client
import smpplib.consts as smpp_constants
import smpplib.gsm as smpp_gsm
from fastapi.logger import logger
from loguru import logger as loguru_logger

from app.constants import PROVIDER_TRACKER, SMPP_RESPONSE_STATUSES, OdooSmsStatusEnum
from app.core.exceptions import AppException
from app.core.service_interfaces import SMSServiceInterface
from app.repositories import SmsProviderReportRepository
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


class SmppIntegration(SMSServiceInterface):
    client: str
    host: str
    port: str
    username: str
    password: str

    def __init__(
        self, provider_report: SmsProviderReportRepository, redis_service: RedisService
    ):
        self.sms_provider_report_repository = provider_report
        self.redis_service = redis_service
        self.lock = threading.Lock()
        self.client_connection = None

    def get_connection(self, recipients, exc=False):
        if self.client_connection is None or exc:
            with self.lock:
                if not self.client_connection or exc:
                    loguru_logger.info(f"creating new {self.client} connection instance")
                    self._disconnect_from_host(self.client_connection)
                    self.client_connection = self._connect_to_host(recipients)
        elif (
            self.client_connection
            and getattr(self.client_connection, "state", None)
            != smpp_constants.SMPP_CLIENT_STATE_BOUND_TRX
        ):
            with self.lock:
                if (
                    self.client_connection
                    and getattr(self.client_connection, "state", None)
                    != smpp_constants.SMPP_CLIENT_STATE_BOUND_TRX
                ):
                    loguru_logger.info(f"refreshing {self.client} connection instance")
                    self._disconnect_from_host(self.client_connection)
                    self.client_connection = self._connect_to_host(recipients)
        return self.client_connection

    def _connect_to_host(self, recipients):
        client = smpp_client.Client(
            host=self.host, port=self.port, timeout=30, allow_unknown_opt_params=True
        )
        try:
            loguru_logger.info(f"establishing {self.client} connection")
            client.connect()
            return self._bind_as_transceiver(client=client)
        except Exception as exc:
            self._disconnect_from_host(self._unbind_from_host(client))
            raise AppException.InternalServerException(error_message=(exc, recipients))

    # noinspection PyMethodMayBeStatic
    def _disconnect_from_host(self, client: Union[smpp_client.Client, None]):
        if hasattr(client, "state"):
            loguru_logger.info("disconnecting from previous connection")
            client.disconnect()
        return None

    # noinspection PyMethodMayBeStatic
    def _bind_as_transceiver(self, client: Union[smpp_client.Client, None]):
        if client.state != smpp_constants.SMPP_CLIENT_STATE_BOUND_TRX:
            loguru_logger.info("binding as transceiver")
            client.bind_transceiver(system_id=self.username, password=self.password)
        return client

    # noinspection PyMethodMayBeStatic
    def _unbind_from_host(self, client: Union[smpp_client.Client, None]):
        if hasattr(client, "state") and client.state not in [
            smpp_constants.SMPP_CLIENT_STATE_OPEN,
            smpp_constants.SMPP_CLIENT_STATE_CLOSED,
        ]:
            loguru_logger.info("unbinding")
            client.unbind()
        return client

    # noinspection PyMethodMayBeStatic
    def _prepare_message(self, message):
        loguru_logger.info("preparing sms message")
        message_parts, _, _ = smpp_gsm.make_parts(message)
        return message_parts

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
        client = self.get_connection(recipients=recipients)
        message_parts = self._prepare_message(message)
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
                        )
                        resp = client.read_pdu()
                        loguru_logger.info(f"{resp} as request acknowledgement")
                        ack_date = datetime.utcnow()
                        smsc_response.append((recipient, resp, ack_date))
                        break
                    except Exception as exc:
                        loguru_logger.info(
                            f"smsc response prior to error {smsc_response}"
                        )
                        loguru_logger.error(f"{self.client}_Error{recipient, exc}")
                        smsc_response = self._handle_smsc_response(
                            user_id=user_id,
                            report_id=report_id,
                            smsc_response=smsc_response,
                        )
                        difference = list_of_dict_to_set(recipients) - success
                        client = self.get_connection(
                            recipients=set_to_list_of_dict(difference), exc=True
                        )
                        retry += 1
            success.add(tuple(sorted(recipient.items())))
        return success, smsc_response

    def _handle_smsc_response(
        self, user_id: str, report_id: str, smsc_response: list, webhook_url: str = None
    ) -> list:
        """
        The commented-out code represents the actual implementation of the
        `_handle_smsc_response` method. The uncommented code is a temporary code
        currently in place to address an infrastructure issue where the database
        occasionally enters a read-only state, preventing the application from
        fulfilling its responsibilities.
        """
        # loguru_logger.info(f"handling client responses {smsc_response}")
        # for data in smsc_response:
        #     smsc_report = {}
        #     recipient, response, ack_date = data
        #     res, message_id = self._message_id(response)
        #     if response.command == "deliver_sm" and response.short_message:
        #         smsc_report = self._deliver_sm(response)
        #     self.sms_provider_report_repository.create(
        #         obj_in={
        #             "name": self.client,
        #             "recipient": recipient,
        #             "acknowledged_date": ack_date,
        #             "message_id": message_id,
        #             "delivery_report_id": report_id,
        #             "created_by": user_id,
        #             "updated_by": user_id,
        #             **smsc_report,
        #         }
        #     )
        # return []
        loguru_logger.info(f"handling client responses {smsc_response}")
        webhook_data = defaultdict(list)
        for data in smsc_response:
            smsc_report = {}
            recipient, response, ack_date = data
            res, message_id = self._message_id(response)
            if response.command == "deliver_sm" and response.short_message:
                smsc_report = self._deliver_sm(response)
            provider_report = {
                "name": self.client,
                "recipient": recipient.get("number"),
                "acknowledged_date": str(ack_date),
                "message_id": message_id,
                "delivery_report_id": report_id,
                "created_by": user_id,
                "updated_by": user_id,
                **smsc_report,
            }
            try:
                self.sms_provider_report_repository.create(provider_report)
                webhook_data[
                    provider_report.get("message_status", OdooSmsStatusEnum.sent.value)
                ].append(recipient.get("uuid"))
            except AppException.BadRequestException:
                cache_provider_record(
                    key=str(uuid.uuid4()),
                    data=provider_report,
                    redis_instance=self.redis_service,
                )
            else:
                self.save_provider_record()
        call_odoo_webhook(url=webhook_url, data=webhook_data)
        return []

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
            "error": delivery_receipt.get("err"),
        }

    def query_sms_status(self, **kwargs):
        raise NotImplementedError

    def send(self, sender: str, recipients: List[dict], message: str, **kwargs):
        total_success = set()
        user_id = kwargs.get("user_id")
        report_id = kwargs.get("report_id")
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
                if len(affected_recipients) < len(batch):
                    total_success = total_success.union(
                        list_of_dict_to_set(batch)
                        - list_of_dict_to_set(affected_recipients)
                    )
                logger.critical(f"{self.client}_Error{exception, affected_recipients})")
                difference = list_of_dict_to_set(recipients) - total_success
                return set_to_list_of_dict(difference)
        difference = list_of_dict_to_set(recipients) - total_success
        return set_to_list_of_dict(difference)

    def save_provider_record(self):
        tracker: list = json.loads(self.redis_service.get(PROVIDER_TRACKER) or "[]")
        total_records = 5 if len(tracker) > 5 else len(tracker)
        if tracker:
            for index in range(0, total_records):
                try:
                    self.sms_provider_report_repository.create(
                        json.loads(self.redis_service.get(tracker[index]))
                    )
                    self.redis_service.set(
                        PROVIDER_TRACKER, json.dumps(tracker[index + 1 :])
                    )
                except AppException.BadRequestException:
                    break
        return None
