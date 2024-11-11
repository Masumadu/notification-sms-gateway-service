from .test_sms_plan_price_data import SmsPlanPriceTestData


class SmsPlanDiscountTestData(SmsPlanPriceTestData):
    @property
    def existing_sms_discount_test_data(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "plan_id": self.existing_sms_plan_test_data.get("id"),
            "price_id": self.existing_sms_price_test_data.get("id"),
            "percentage": 10,
            "amount": 90,
            "is_active": False,
            "activated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "effective_date": "2023-12-12T13:32:03.328Z",
            "expiration_date": "2023-12-12T13:32:03.328Z",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-12-12T13:32:03.328Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-12-12T13:32:03.328Z",
        }

    @property
    def create_sms_discount_test_data(self):
        return {"plan_id": self.existing_sms_price_test_data.get("plan_id"), "amount": 1}
