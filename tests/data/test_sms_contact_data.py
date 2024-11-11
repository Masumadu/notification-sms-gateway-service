class SmsContactTestData:
    @property
    def existing_sms_contact_test_data(self):
        return {
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "group_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "first_name": "string",
            "last_name": "string",
            "phone": "string1234556",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-10T16:52:17.688Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-10T16:52:17.688Z",
            "is_deleted": True,
            "deleted_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "deleted_at": "2023-07-10T16:52:17.688Z",
        }

    @property
    def create_contact_test_data(self):
        return {
            "group_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "first_name": "string",
            "last_name": "string",
            "phone": "0500000000",
        }
