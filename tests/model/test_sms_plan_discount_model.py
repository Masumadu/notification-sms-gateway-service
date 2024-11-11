import pytest

from app.models import SmsPlanDiscountModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestSmsPlanDiscountModel(BaseTestCase):
    @pytest.mark.model
    def test_sms_plan_discount_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(SmsPlanDiscountModel).get(
                self.sms_plan_discount_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "plan_id")
        assert hasattr(result, "price_id")
        assert hasattr(result, "percentage")
        assert hasattr(result, "amount")
        assert hasattr(result, "is_active")
        assert hasattr(result, "activated_by")
        assert hasattr(result, "effective_date")
        assert hasattr(result, "expiration_date")
        assert hasattr(result, "created_by")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")

    @pytest.mark.model
    def test_sms_plan_expired_discount_model(self, test_app):
        result = SmsPlanDiscountModel.expired_discount()
        assert not result
        assert isinstance(result, list)
