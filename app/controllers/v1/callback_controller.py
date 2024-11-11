from datetime import datetime

from fastapi.logger import logger

from app.core.exceptions import AppException
from app.repositories import SmsProviderReportRepository


class CallbackController:
    def __init__(self, sms_provider_report_repository: SmsProviderReportRepository):
        self.sms_provider_report_repository = sms_provider_report_repository

    def wire_pick(self, obj_data: dict) -> dict:
        message_id, status = obj_data.get("message_id"), obj_data.get("status")
        try:
            self.sms_provider_report_repository.update(
                filter_params={"message_id": message_id},
                obj_in={
                    "message_status": status,
                    "message_status_date": datetime.utcnow(),
                },
            )
        except AppException.NotFoundException:
            logger.error(f"WirePickError{message_id, status} not found")
        return obj_data

    def npontu(self, obj_data: dict) -> dict:
        message_id, status = obj_data.get("message_id"), obj_data.get("status")
        try:
            self.sms_provider_report_repository.update(
                filter_params={"message_id": message_id},
                obj_in={
                    "message_status": status,
                    "message_status_date": datetime.utcnow(),
                },
            )
        except AppException.NotFoundException:
            logger.error(f"WirePickError{message_id, status} not found")
        return obj_data
