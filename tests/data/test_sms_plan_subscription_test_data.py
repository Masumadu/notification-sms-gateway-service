from .test_sms_plan_data import SmsPlanTestData


class SmsPlanSubscriptionTestData(SmsPlanTestData):
    @property
    def existing(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "plan_id": self.existing_sms_plan_test_data.get("id"),
            "limit": 0,
            "usage": 0,
            "is_active": True,
            "effective_date": "2023-12-07T08:05:29.599Z",
            "expiration_date": "2023-12-07T08:05:29.599Z",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-12-07T08:05:29.599Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-12-07T08:05:29.599Z",
        }

    def new(self, plan_id=None):
        return {"plan_id": plan_id or self.existing_sms_plan_test_data.get("id")}
