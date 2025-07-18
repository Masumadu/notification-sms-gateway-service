import random
import uuid
from string import digits


class SmsTestData:
    @property
    def existing_sms(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f600fa6",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "sender": "newgas",
            "message": "string",
            "priority": "low",
            "is_scheduled": True,
            "scheduled_date": "2023-07-10T15:41:23.136Z",
            "total_recipients": 1,
            "status": "successful",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
        }

    def send_sms(self, sender: str):
        return {
            "sender": sender,
            "recipients": ["0500228274"],
            "tags": ["order"],
            "priority": "low",
            "message": "string",
            "webhook_url": "https://example.com/webhook",
        }

    def send_sms_batch(self, sender: str):
        return {
            "sender": sender,
            "recipients": [
                "233" + "".join(random.choices(digits, k=7)) for _ in range(0, 600)
            ],
            "tags": ["order"],
            "priority": "low",
            "message": "string",
            "webhook_url": "https://example.com/webhook",
        }

    def send_sms_odoo(self, sender: str, id_: str = None):
        return {
            "sender": sender,
            "recipients": [{"uuid": id_ or str(uuid.uuid4()), "number": "0500228274"}],
            "tags": ["order"],
            "priority": "low",
            "message": "string",
            "webhook_url": "https://example.com/webhook",
        }

    @property
    def existing_sms_task(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f600fa6",
            "sms_id": self.existing_sms.get("id"),
            "total_recipients": 1,
            "status": "successful",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
        }

    @property
    def existing_sms_recipient(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f600fa6",
            "batch_id": self.existing_sms_task.get("id"),
            "phone": "0200000000",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
        }

    @property
    def existing_sms_recipient_request(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f600fa6",
            "recipient_id": self.existing_sms_recipient.get("id"),
            "request_id": str(uuid.uuid4()),
            "is_processed": True,
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
        }

    @property
    def sms_batch(self):
        return {
            "sms_id": "3fa85f64-5717-4562-b3fc-2c963f600fa6",
            "sender": "newgas",
            "recipients": ["0500228274"],
            "tags": ["order"],
            "priority": "high",
            "message": "string",
            "webhook_url": "https://example.com/webhook",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f600fa6",
            "trade_name": "newgas",
        }

    @property
    def odoo_sms_batch(self):
        return {
            "sms_id": "3fa85f64-5717-4562-b3fc-2c963f600fa6",
            "sender": "newgas",
            "recipients": [{"number": "0500228274", "uuid": str(uuid.uuid4())}],
            "tags": ["order"],
            "priority": "high",
            "message": "string",
            "webhook_url": "https://example.com/webhook",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f600fa6",
            "trade_name": "newgas",
            "odoo": True,
        }
