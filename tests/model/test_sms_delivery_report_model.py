import pytest

from app.models import SmsDeliveryReportModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestSmsDeliveryReportModel(BaseTestCase):
    @pytest.mark.model
    def test_sms_delivery_report_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(SmsDeliveryReportModel).get(
                self.sms_delivery_report_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "sms_id")
        assert hasattr(result, "sms_type")
        assert hasattr(result, "provider")
        assert hasattr(result, "status")
        assert hasattr(result, "total_recipients")
        assert hasattr(result, "comment")
        assert hasattr(result, "created_by")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")
