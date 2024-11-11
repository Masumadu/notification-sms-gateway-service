from app.constants import SenderIdStatusEnum


class SmsSenderIdTestData:
    @property
    def existing_sms_sender_id_test_data(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "sender": "0500228274",
            "description": "string",
            "status": SenderIdStatusEnum.approved,
            "approved_at": "2023-07-11T09:11:23.805Z",
            "approved_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-11T09:11:23.805Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-11T09:11:23.805Z",
            "is_deleted": True,
            "deleted_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "deleted_at": "2023-07-11T09:11:23.805Z",
        }

    @property
    def create_sms_sender_id_test_data(self):
        return {"sender": "0500228375", "description": "string"}
