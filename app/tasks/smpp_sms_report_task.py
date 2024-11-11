from loguru import logger
from smpplib.exceptions import ConnectionError

from app.constants import SMPP_ERROR_CODE, SMPP_MESSAGE_STATE
from app.core.exceptions import AppException
from app.models import SmsProviderReportModel
from app.utils import delivery_duration, parse_status_date


def smpp_sms_report(gateway):
    message_reports = SmsProviderReportModel.load_reports(gateway.client)
    logger.info(f"Total Records Processing -> {len(message_reports)}")
    try:
        client = gateway.connect_to_host()
        for report in message_reports:
            try:
                response = gateway.query_sms_status(
                    message_id=report.message_id,
                    client=client,
                    sender=report.sms_sender or report.bulk_sender,
                )
                if response.command == "query_sm_resp":
                    data = {
                        "message_status": SMPP_MESSAGE_STATE.get(response.message_state),
                        "error": SMPP_ERROR_CODE.get(
                            response.error_code,
                            f"ErrorCode({response.error_code}) occurred",
                        ),
                    }
                    if response.final_date:
                        final_date = parse_status_date(
                            date_string=str(response.final_date, encoding="utf-8")
                        )
                        data["message_status_date"] = final_date
                        data["is_final_status"] = True
                        data["delivery_duration_sec"] = delivery_duration(
                            ack_date=report.acknowledged_date, final_date=final_date
                        )
                    gateway.sms_provider_report_repository.update_by_id(
                        obj_id=report.id, obj_in=data
                    )
            except (ConnectionError, TimeoutError) as exc:
                logger.error(f"{gateway.client}ReportError(error: {exc})")
                client = gateway.connect_to_host()
    except AppException.InternalServerException as exc:
        logger.error(f"{gateway.client}ReportError(error: {exc})")
