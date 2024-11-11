import pytest

from app.models import SmsPlanModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestSmsPlanModel(BaseTestCase):
    @pytest.mark.model
    def test_sms_plan_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(SmsPlanModel).get(self.sms_plan_model.id)
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "name")
        assert hasattr(result, "description")
        assert hasattr(result, "max_sms")
        assert hasattr(result, "is_daily")
        assert hasattr(result, "is_monthly")
        assert hasattr(result, "is_yearly")
        assert hasattr(result, "is_active")
        assert hasattr(result, "activated_by")
        assert hasattr(result, "effective_date")
        assert hasattr(result, "expiration_date")
        assert hasattr(result, "created_by")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_by")
        assert hasattr(result, "deleted_at")

    @pytest.mark.model
    def test_sms_plan_disable_expired_plan_model(self, test_app):
        result = SmsPlanModel.disable_expired_plan()
        assert result
