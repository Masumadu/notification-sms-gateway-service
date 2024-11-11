class SmsPlanTestData:
    @property
    def existing_sms_plan_test_data(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "name": "string",
            "description": "string",
            "max_sms": 90,
            "is_daily": True,
            "is_monthly": False,
            "is_yearly": False,
            "is_active": False,
            "activated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "effective_date": "2023-08-18T12:33:21.314Z",
            "expiration_date": "2023-08-18T12:33:21.314Z",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-08-18T12:33:21.314Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-08-18T12:33:21.314Z",
            "is_deleted": False,
            "deleted_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "deleted_at": "2023-08-18T12:33:21.314Z",
        }

    @property
    def create_sms_plan_test_data(self):
        return {
            "name": "Diamond Plan",
            "description": "Plan is suitable for businesses and organizations",
            "max_sms": 1500,
        }

    @property
    def update_sms_plan_test_data(self):
        return {
            "plan_id": self.existing_sms_plan_test_data.get("id"),
            "name": "Gold Plan",
            "description": "Plan is suitable for businesses and organizations",
            "max_sms": 2000,
        }
