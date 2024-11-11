import smpplib.consts as smpp_constants
from loguru import logger

from app.constants import SmsRouteEnum
from app.repositories import SmsProviderReportRepository, SmsProviderRepository
from app.services import RedisService
from config import settings

from .smpp_integration import SmppIntegration


class AirtelTigoGateway(SmppIntegration):
    client = SmsRouteEnum.airtel_tigo.value.title().replace("_", "")

    def __init__(
        self,
        sms_provider_report_repository: SmsProviderReportRepository,
        sms_provider_repository: SmsProviderRepository,
        redis_service: RedisService,
    ):
        super().__init__(
            host=settings.airtel_tigo_host,
            port=settings.airtel_tigo_port,
            username=settings.airtel_tigo_system_id,
            password=settings.airtel_tigo_system_password,
            sms_provider_report_repository=sms_provider_report_repository,
            sms_provider_repository=sms_provider_repository,
            redis_service=redis_service,
        )

    def _submit_sms(self, client, **kwargs):
        logger.info(f"SubmittingMessage({self.client})")
        return client.send_message(
            source_addr_ton=smpp_constants.SMPP_TON_UNK,
            source_addr_npi=smpp_constants.SMPP_NPI_UNK,
            source_addr=kwargs.get("sender"),
            dest_addr_ton=smpp_constants.SMPP_TON_UNK,
            dest_addr_npi=smpp_constants.SMPP_NPI_UNK,
            destination_addr=kwargs.get("recipient"),
            short_message=kwargs.get("message"),
            data_coding=0x00,
            esm_class=0x40 if self.concatenate_msg(kwargs.get("esm_class")) else 0x00,
            registered_delivery=True,
        )

    @classmethod
    def connection_string(cls):
        return (
            cls.client,
            settings.airtel_tigo_host,
            settings.airtel_tigo_port,
            settings.airtel_tigo_system_id,
            settings.airtel_tigo_system_password,
        )
