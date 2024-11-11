import json
import uuid
from collections import defaultdict
from datetime import datetime
from queue import Queue
from threading import Lock, Semaphore
from typing import List

import smpplib.client as smpp_client
import smpplib.consts as smpp_const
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
from config import settings


class SmppIntegration(SMSServiceInterface):
    client = None

    def __init__(
        self,
        host: str,
        port: int,
        username: str,
        password: str,
        provider_report: SmsProviderReportRepository,
        redis_service: RedisService,
    ):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.sms_provider_report_repository = provider_report
        self.redis_service = redis_service
        self.pool_size = settings.sms_gw_connection_pool
        self.pool = Queue(maxsize=self.pool_size)
        self.semaphore = Semaphore(self.pool_size)
        self.lock = Lock()

    def _initialize_connection_pool(self, recipients):
        """Initialize the pool with a fixed number of connections."""
        if self.pool.empty():
            with self.lock:
                if self.pool.empty():
                    for _ in range(self.pool.maxsize):
                        try:
                            self.pool.put(self._client_connection())
                        except Exception as exc:
                            with self.pool.mutex:
                                self.pool.queue.clear()
                            self.semaphore.release()
                            raise AppException.InternalServerException(
                                error_message=(exc, recipients)
                            )

    # noinspection PyMethodMayBeStatic
    def _client_connection(self):
        client = smpp_client.Client(
            host=self.host, port=self.port, timeout=30, allow_unknown_opt_params=True
        )
        client.connect()
        return client

    # noinspection PyMethodMayBeStatic
    def _bind_to_client(self, client):
        if client.state != smpp_const.SMPP_CLIENT_STATE_BOUND_TRX:
            loguru_logger.info(f"binding to {self.client} as transceiver")
            client.bind_transceiver(system_id=self.username, password=self.password)
        return client

    # noinspection PyMethodMayBeStatic
    def _unbind_from_client(self, client):
        if client.state not in [
            smpp_const.SMPP_CLIENT_STATE_OPEN,
            smpp_const.SMPP_CLIENT_STATE_CLOSED,
        ]:
            loguru_logger.info(f"unbinding from client {self.client}")
            client.unbind()
        return client

    # noinspection PyMethodMayBeStatic
    def _disconnect_from_client(self, client):
        loguru_logger.info(f"disconnecting from {self.client}")
        client.disconnect()
        return None

    def _borrow_connection(self, recipients, replace_client=None):
        """Borrow a connection from the pool."""
        self._initialize_connection_pool(recipients)
        while True:
            loguru_logger.info(f"{self.client} connection pool size {self.pool.qsize()}")
            client = replace_client or self.pool.get()
            try:
                return self._bind_to_client(client)
            except Exception:
                self._disconnect_from_client(client)
                try:
                    self.pool.put_nowait(self._client_connection())
                except Exception as exc:
                    self._return_connection(client)
                    self.semaphore.release()
                    raise AppException.InternalServerException(
                        error_message=(exc, recipients)
                    )

    def _return_connection(self, client):
        """Return a connection to the pool."""
        client = self._unbind_from_client(client)
        self.pool.put_nowait(client)
        self.semaphore.release()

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
        self.semaphore.acquire()  # Acquire semaphore to limit access
        success, smsc_response, retry = set(), [], 0
        client = self._borrow_connection(recipients)
        loguru_logger.info(f"preparing {self.client} sms message")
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
                        loguru_logger.info(f"{resp} acknowledgement from {self.client}")
                        ack_date = datetime.utcnow()
                        smsc_response.append((recipient, resp, ack_date))
                        break
                    except Exception as exc:
                        loguru_logger.warning(
                            f"smsc response prior to error {smsc_response}"
                        )
                        loguru_logger.error(f"{self.client}Error{recipient, exc}")
                        smsc_response = self._handle_smsc_response(
                            user_id=user_id,
                            report_id=report_id,
                            smsc_response=smsc_response,
                        )
                        difference = list_of_dict_to_set(recipients) - success
                        client = self._borrow_connection(
                            recipients=set_to_list_of_dict(difference),
                            replace_client=client,
                        )
                        retry += 1
            success.add(tuple(sorted(recipient.items())))
        self._return_connection(client)
        return success, smsc_response

    def _handle_smsc_response(
        self, user_id: str, report_id: str, smsc_response: list, webhook_url: str = None
    ) -> list:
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
                webhook_data[
                    provider_report.get("message_status", OdooSmsStatusEnum.sent.value)
                ].append(recipient.get("uuid"))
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

    # noinspection PyMethodMayBeStatic
    def concatenate_msg(self, esm_class):
        if esm_class == smpp_const.SMPP_MSGTYPE_DEFAULT:
            return False
        return True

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
                logger.critical(f"{self.client}Error{exception, affected_recipients})")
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
