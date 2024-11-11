import threading

import smpplib.consts as smpp_constants
from loguru import logger

from app.constants import SmsRouteEnum
from app.repositories import SmsProviderReportRepository
from app.services import RedisService
from config import settings

from .smpp_transmitter_v1 import SmppIntegration


class VodafoneGateway(SmppIntegration):
    _instance = None
    _lock = threading.Lock()
    client = SmsRouteEnum.vodafone.value.title().replace("_", "")
    host = settings.vodafone_host
    port = settings.vodafone_port
    username = settings.vodafone_system_id
    password = settings.vodafone_system_password

    def __new__(
        cls,
        sms_provider_report_repository: SmsProviderReportRepository,
        redis_service: RedisService,
    ):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(
        self,
        sms_provider_report_repository: SmsProviderReportRepository,
        redis_service: RedisService,
    ):
        self.sms_provider_report_repository = sms_provider_report_repository
        super().__init__(
            provider_report=sms_provider_report_repository, redis_service=redis_service
        )

    # noinspection PyMethodMayBeStatic
    def _submit_sms(self, client, **kwargs):
        logger.info(f"submitting message to {self.client}")
        return client.send_message(
            source_addr_ton=smpp_constants.SMPP_TON_ALNUM,
            source_addr_npi=smpp_constants.SMPP_NPI_UNK,
            source_addr=kwargs.get("sender"),
            dest_addr_ton=smpp_constants.SMPP_TON_INTL,
            dest_addr_npi=smpp_constants.SMPP_NPI_ISDN,
            destination_addr=kwargs.get("recipient")[1:],
            short_message=kwargs.get("message"),
            data_coding=0x00,
            esm_class=0x03,
            registered_delivery=True,
        )

    def query_sms_status(self, message_id, client, sender):
        logger.info(f"query sms report from {self.client}")
        client.query_message(
            source_addr_ton=smpp_constants.SMPP_TON_UNK,
            source_addr_npi=smpp_constants.SMPP_NPI_UNK,
            message_id=message_id,
            source_addr=sender,
        )
        response = client.read_pdu()
        logger.info(f"query response -> {response}")
        return response

    @classmethod
    def connection_string(cls):
        return (
            cls.client,
            cls.host,
            cls.port,
            cls.username,
            cls.password,
        )
