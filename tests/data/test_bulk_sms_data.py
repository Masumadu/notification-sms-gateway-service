from .test_sms_template_data import SmsTemplateTestData


class BulkSmsTestData(SmsTemplateTestData):
    @property
    def existing_bulk_sms_test_data(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f600fa6",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "sender": "0344844844",
            "recipients": ["0500228272", "0500228278", "0500228276"],
            "group_ids": ["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
            "message": "string",
            "is_scheduled": True,
            "scheduled_date": "2023-07-10T15:41:23.136Z",
        }

    @property
    def send_bulk_sms_test_data(self):
        return {
            "sender": "0500228274",
            "recipients": ["0500228274"],
            "group_ids": ["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
            "message": "string",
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
    def send_bulk_sms_with_template(self):
        return {
            "recipients": ["0500228274"],
            "group_ids": ["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
            "is_scheduled": True,
            "scheduled_date": "2023-07-11T08:38:47.335Z",
            "template_id": self.existing_sms_template_test_data.get("id"),
            "keywords": {"sample_key": "key_value"},
        }

    @property
    def send_bulk_sms_with_template_with_no_sender(self):
        return {
            "sender": "",
            "recipients": ["0500228274"],
            "group_ids": ["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
            "is_scheduled": True,
            "scheduled_date": "2023-07-11T08:38:47.335Z",
            "template_id": self.existing_sms_template_test_data.get("id"),
            "keywords": {"sample_key": "key_value"},
        }

    @property
    def send_bulk_sms_to_odoo_recipients(self):
        return {
            "sender": "0500228274",
            "recipients": [
                {"number": "0500228274", "uuid": "3fa85f64-5717-4562-b3fc-2c963f66afa6"}
            ],
            "message": "string",
            "webhook_url": "string",
        }
