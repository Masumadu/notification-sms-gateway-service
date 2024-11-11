from .test_sms_delivery_report_data import SmsDeliveryReportTestData


class SmsProviderTestData(SmsDeliveryReportTestData):
    @property
    def existing_provider(self):
        return {
            "provider": "vodafone",
            "code": "050",
            "created_by": "e1185a35-b1b2-4f42-8a4c-5876d3965e88",
            "updated_by": "e1185a35-b1b2-4f42-8a4c-5876d3965e88",
        }

    @property
    def existing_provider_report(self):
        return {
            "name": "vodafone",
            "recipient": "0500034560",
            "message_id": "e1185a35-b1b2-4f42-8a4c-5876d3965e88",
            "message_status": "successful",
            "delivery_report_id": self.existing_sms_delivery_report_test_data.get("id"),
        }

    @property
    def create_provider(self):
        return {"provider": "vodafone", "code": "020"}
