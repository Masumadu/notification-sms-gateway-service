import os
import socket
import sys
import time
import uuid
from threading import Event, Thread

import smpplib.client as smpp_client
import smpplib.consts as smpp_constants
from loguru import logger as loguru_logger
from smpplib import smpp

# Add "app" root to PYTHONPATH so we can import from app i.e. from app import create_app.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.constants import SMPP_RESPONSE_STATUSES
from app.core.exceptions import AppException
from app.providers import AirtelTigoGateway
from app.repositories import SmsProviderReportRepository
from app.utils import (
    clean_delivery_receipt,
    delivery_duration,
    extract_pdu_field,
    parse_status_date,
)


class SmppListener(SmsProviderReportRepository):
    def __init__(
        self,
        gateway: str,
        host: str,
        port: int,
        username: str,
        password: str,
        new_listener_: Event,
    ):
        self.gateway = gateway
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.new_listener = new_listener_
        super().__init__()

    def start(self):
        listener_id = uuid.uuid4()
        loguru_logger.info(f"[{self.gateway} | NewListener({listener_id}) | Received]")
        client = smpp_client.Client(
            host=self.host, port=self.port, allow_unknown_opt_params=True
        )
        try:
            client = self.create_socket_connection(client, listener_id)
            loguru_logger.info(
                f"[{self.gateway} | NewListener({listener_id}) | SocketConnection | Established]"  # noqa
            )
            enquire_link_time, log_time = time.time(), time.time()
            while True:
                try:
                    enquire_link_time, log_time = self.read_from_socket(
                        client, listener_id, enquire_link_time, log_time
                    )
                except Exception as exc:
                    self.new_listener.set()
                    loguru_logger.error(
                        f"[{self.gateway} | Listener({listener_id}) | ReadError({exc})]\n"  # noqa
                    )
                    break
        except Exception as exc:
            self.disconnect_from_connection(client)
            self.new_listener.set()
            loguru_logger.error(
                f"[{self.gateway} | NewListener({listener_id}) | SocketConnectionError({exc})]"
            )
            return None

    def create_socket_connection(self, client, listener_id):
        client.set_message_received_handler(lambda pdu: self.handle_deliver_sm(pdu))
        client.connect()
        loguru_logger.info(
            f"[{self.gateway} | Listener({listener_id}) | Connection | Successful]"
        )
        client.bind_transceiver(system_id=self.username, password=self.password)
        loguru_logger.info(
            f"[{self.gateway} | Listener({listener_id}) | Binding | Successful]"
        )
        return client

    # noinspection PyMethodMayBeStatic
    def disconnect_from_connection(self, client):
        if client.state not in [
            smpp_constants.SMPP_CLIENT_STATE_OPEN,
            smpp_constants.SMPP_CLIENT_STATE_CLOSED,
        ]:
            client.unbind()
        client.disconnect()
        return None

    # noinspection PyMethodMayBeStatic
    def read_from_socket(self, client, listener_id, enquire_link_time, log_time):
        current_time = time.time()
        try:
            client.read_once(auto_send_enquire_link=False)
            if current_time - log_time >= 5 * 60:
                loguru_logger.info(
                    f"[{self.gateway} | Listener({listener_id}) | Awaiting | IncomingPDU]\n"
                )
                log_time = current_time
        except socket.timeout:
            if current_time - enquire_link_time >= 30:
                pdu = smpp.make_pdu("enquire_link", client=client)
                client.send_pdu(pdu)
                enquire_link_time = current_time
        return enquire_link_time, log_time

    def handle_deliver_sm(self, pdu):
        loguru_logger.info(f"[{self.gateway} | SmsStatusReport  | {pdu} | Received]")
        if pdu.command == "deliver_sm" and pdu.short_message:
            delivery_receipt, message_ids = self.get_status_report(pdu)
            ack_date = parse_status_date(delivery_receipt.get("submit_date"))
            done_date = parse_status_date(delivery_receipt.get("done_date"))
            delivery_sec = delivery_duration(ack_date=ack_date, final_date=done_date)
            for index, data in enumerate(message_ids):
                field, message_id = data
                try:
                    loguru_logger.info(
                        f"[{self.gateway} | SmsStatusUpdate | DeliveryReceipt{field, message_id} | Processing]"  # noqa
                    )
                    self.update(
                        filter_params={"message_id": message_id},
                        obj_in={
                            "acknowledged_date": ack_date,
                            "is_final_status": True,
                            "comment": SMPP_RESPONSE_STATUSES.get(
                                delivery_receipt.get("stat"),
                                delivery_receipt.get("stat"),
                            ),
                            "message_status_date": done_date,
                            "delivery_duration_sec": delivery_sec,
                            "error": delivery_receipt.get("err"),
                        },
                    )
                    loguru_logger.info(
                        f"[{self.gateway} | SmsStatusUpdate| DeliveryReceipt{field, message_id} | Successful]\n"  # noqa
                    )
                except AppException.NotFoundException as exc:
                    if index == len(message_ids) - 1:
                        loguru_logger.error(
                            f"[{self.gateway} | SmsStatusUpdate | DeliveryReceipt{message_ids} | Failed({exc})]\n"  # noqa
                        )
        else:
            loguru_logger.error(
                f"[{self.gateway} | SmsStatusReport | {pdu} | Unhandled]\n"
            )

    # noinspection PyMethodMayBeStatic
    def get_status_report(self, pdu_):
        message_ids = []
        field, data = extract_pdu_field(pdu_, "short_message")
        delivery_receipt = clean_delivery_receipt(data=data)
        receipt, receipt_id = extract_pdu_field(pdu_, "receipted_message_id")
        if receipt_id:
            message_ids.append((receipt, receipt_id))
        delivery_id = delivery_receipt.get("id")
        if delivery_id:
            message_ids.append((f"{field}_id", delivery_id))
        return delivery_receipt, message_ids


def manage_listener(
    gateway: str,
    host: str,
    port: int,
    username: str,
    password: str,
    create_listener_: Event,
):
    while True:
        if create_listener_.is_set():
            create_listener_.clear()
            listener = SmppListener(
                gateway, host, port, username, password, create_listener_
            )
            Thread(target=listener.start).start()


if __name__ == "__main__":
    bind_to_smsc = [
        AirtelTigoGateway.connection_string(),
        # VodafoneGateway.connection_string(),
    ]
    receivers = []
    for gateway_, host_, port_, system_id_, password_ in bind_to_smsc:
        receivers.append(gateway_)
        new_listener = Event()
        new_listener.set()
        Thread(
            target=manage_listener,
            kwargs={
                "gateway": gateway_,
                "host": host_,
                "port": port_,
                "username": system_id_,
                "password": password_,
                "create_listener_": new_listener,
            },
        ).start()
    loguru_logger.info(
        f"[Process | {os.getpid()} | Receivers{receivers} | Awaiting | DeliveryReceipt]\n"
    )
