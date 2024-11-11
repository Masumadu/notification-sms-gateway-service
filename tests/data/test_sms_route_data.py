from app.constants import MessageTypeEnum, SmsProviderEnum, SmsRouteEnum


class SmsRouteTestData:
    @property
    def existing_sms_route(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "recipient": SmsProviderEnum.vodafone.value,
            "route": SmsRouteEnum.sms_eagle.value,
            "message_type": MessageTypeEnum.generic.value,
            "priority": 10,
            "is_active": True,
        }

    @property
    def new_route_test_data(self):
        return {
            "recipient": "vodafone",
            "route": "airtel_tigo",
            "cost_per_sms": 0.019,
            "message_type": MessageTypeEnum.password.value,
            "priority": 2,
            "is_active": False,
        }

    @property
    def update_route_test_data(self):
        return {
            "recipient": "vodafone",
            "route": "airtel_tigo",
            "priority": 3,
            "is_active": True,
        }

    @property
    def reset_route_test_data(self):
        return {"routes": [{"id": self.existing_sms_route.get("id"), "priority": 10}]}
