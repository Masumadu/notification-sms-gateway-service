from app.constants import SmsDeliveryStatusEnum, SmsTypeEnum

from .test_bulk_sms_data import BulkSmsTestData
from .test_sms_data import SmsTestData


class SmsDeliveryReportTestData(SmsTestData, BulkSmsTestData):
    @property
    def existing_sms_delivery_report_test_data(self):
        return {
            "id": "3fa85f64-5710-4562-b3fc-2c963f66afa1",
            "sms_id": self.existing_sms_test_data.get("id"),
            "sms_type": SmsTypeEnum.single,
            "provider": "string",
            "status": SmsDeliveryStatusEnum.not_sent_to_provider,
            "total_recipients": 4,
            "comment": "string",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-11T07:40:52.073Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-11T07:40:52.073Z",
        }

    @property
    def existing_bulk_sms_delivery_report_test_data(self):
        return {
            "id": "3fa85f01-5717-4562-b3fc-2c363f66afa6",
            "sms_id": self.existing_bulk_sms_test_data.get("id"),
            "sms_type": SmsTypeEnum.bulk,
            "provider": "string",
            "status": SmsDeliveryStatusEnum.not_sent_to_provider,
            "total_recipients": 4,
            "comment": "string",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-11T07:40:52.073Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-11T07:40:52.073Z",
        }
