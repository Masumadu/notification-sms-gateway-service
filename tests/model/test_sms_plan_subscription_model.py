import pytest

from app.models import SmsPlanSubscriptionModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestSmsPlanSubscriptionModel(BaseTestCase):
    @pytest.mark.model
    def test_sms_plan_subscription_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(SmsPlanSubscriptionModel).get(
                self.sms_plan_subscription_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "user_id")
        assert hasattr(result, "plan_id")
        assert hasattr(result, "limit")
        assert hasattr(result, "usage")
        assert hasattr(result, "is_active")
        assert hasattr(result, "effective_date")
        assert hasattr(result, "expiration_date")
        assert hasattr(result, "created_by")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")

    @pytest.mark.model
    def test_sms_plan_disable_expired_subscription_model(self, test_app):
        result = SmsPlanSubscriptionModel.disable_expired_subscription()
        assert result
