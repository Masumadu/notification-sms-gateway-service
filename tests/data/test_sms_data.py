from app.core.service_interfaces import SmsAttribute

from .test_sms_sender_id_data import SmsSenderIdTestData
from .test_sms_template_data import SmsTemplateTestData


class SmsTestData(SmsTemplateTestData, SmsSenderIdTestData):
    @property
    def existing_sms_test_data(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "sender": "0500228274",
            "recipient": "0247686904",
            "message": "string",
            "is_scheduled": True,
            "scheduled_date": "2023-07-11T07:40:52.073Z",
        }

    @property
    def create_sms_record_test_data(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa1",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "sender": "0500228274",
            "recipient": "0247686904",
            "message": "string",
            "is_scheduled": True,
            "scheduled_date": "2023-07-11T07:40:52.073Z",
        }

    @property
    def send_sms_test_data(self):
        return {
            "sender": self.existing_sms_sender_id_test_data.get("sender"),
            "recipient": "0245678990",
            "message": "string",
            "is_scheduled": True,
            "scheduled_date": "2023-07-11T07:41:50.466Z",
        }

    @property
    def create_task_test_data(self):
        return {
            "sender": "0500228274",
            "recipients": ["0500228274"],
            "recipient": "0500228274",
            "message": "string",
        }

    @property
    def send_sms_with_template_test_data(self):
        return {
            "recipient": "0500228274",
            "is_scheduled": True,
            "scheduled_date": "2023-07-11T08:38:47.335Z",
            "template_id": self.existing_sms_template_test_data.get("id"),
            "keywords": {"sample_key": "key_value"},
        }

    def sms_task(self, report_id, user_id):
        return {
            "sms_attribute": SmsAttribute(
                sender="sender",
                recipients=[([{"number": "0200000000"}], ["sms_eagle"])],
                message="message",
                webhook_url="http://test.com",
            ),
            "report_id": report_id,
            "user_id": user_id,
        }
