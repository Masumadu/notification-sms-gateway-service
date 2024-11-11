import pytest

from app.models import SmsProviderReportModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestSmsProviderReportModel(BaseTestCase):
    @pytest.mark.model
    def test_sms_provider_report_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(SmsProviderReportModel).get(
                self.sms_provider_report_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "name")
        assert hasattr(result, "recipient")
        assert hasattr(result, "message_id")
        assert hasattr(result, "acknowledged_date")
        assert hasattr(result, "message_status")
        assert hasattr(result, "message_status_date")
        assert hasattr(result, "is_final_status")
        assert hasattr(result, "delivery_duration_sec")
        assert hasattr(result, "error")
        assert hasattr(result, "comment")
        assert hasattr(result, "delivery_report_id")
        assert hasattr(result, "created_by")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")

    @pytest.mark.model
    def test_sms_provider_report_load_report(self, test_app):
        result = SmsProviderReportModel.load_reports(
            client=self.sms_provider_report_model.name
        )
        assert result

    @pytest.mark.model
    def test_sms_provider_report_monthly_message(self, test_app):
        result = SmsProviderReportModel.monthly_messages(
            client=self.sms_provider_report_model.name
        )
        assert result
