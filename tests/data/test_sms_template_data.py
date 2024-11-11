from .test_sms_sender_id_data import SmsSenderIdTestData


class SmsTemplateTestData(SmsSenderIdTestData):
    @property
    def existing_sms_template_test_data(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f89afa6",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "name": "test_template",
            "sender_id": self.existing_sms_sender_id_test_data.get("id"),
            "placeholders": [
                {
                    "key": "sample_key",
                    "description": "string",
                    "is_sensitive": True,
                }
            ],
            "content": "template content {{ sample_key }}",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-11T09:23:43.684Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-11T09:23:43.684Z",
            "is_deleted": True,
            "deleted_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "deleted_at": "2023-07-11T09:23:43.684Z",
        }

    @property
    def create_sms_with_template_test_data(self):
        return {
            "name": "new_test",
            "placeholders": [
                {
                    "key": "67E1842r357eNo90794y5KG81v8vD16Q48fQu",
                    "description": "string",
                    "is_sensitive": False,
                }
            ],
            "content": "string",
            "sender": self.existing_sms_sender_id_test_data.get("sender"),
        }
