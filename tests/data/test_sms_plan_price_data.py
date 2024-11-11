from tests.data.test_sms_plan_data import SmsPlanTestData


class SmsPlanPriceTestData(SmsPlanTestData):
    @property
    def existing_sms_price_test_data(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "plan_id": self.existing_sms_plan_test_data.get("id"),
            "cost": 0,
            "rate_per_sms": 0,
            "currency": "string",
            "tax_percentage": 0,
            "tax_amount": 0,
            "discount_percentage": 0,
            "discount_amount": 0,
            "payable_amount": 0,
            "is_active": False,
            "activated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "effective_date": "2023-12-12T13:30:40.881Z",
            "expiration_date": "2023-12-12T13:30:40.881Z",
            "created_at": "2023-12-12T13:30:40.881Z",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-12-12T13:30:40.881Z",
        }

    @property
    def create_sms_price_test_data(self):
        return {
            "plan_id": self.existing_sms_plan_test_data.get("id"),
            "cost": 500,
            "currency": "GHS",
        }
