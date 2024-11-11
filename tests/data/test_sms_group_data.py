class SmsGroupTestData:
    @property
    def existing_sms_group_test_data(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "name": "string",
            "description": "string",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-10T21:02:40.204Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-10T21:02:40.204Z",
            "is_deleted": True,
            "deleted_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "deleted_at": "2023-07-10T21:02:40.204Z",
        }

    @property
    def create_sms_group_test_data(self):
        return {
            "name": "sms_group_1",
            "description": "Sms group for sending administrator sms",
        }
