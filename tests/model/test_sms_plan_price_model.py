import pytest

from app.models import SmsPlanPriceModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestSmsPlanPriceModel(BaseTestCase):
    @pytest.mark.model
    def test_sms_plan_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(SmsPlanPriceModel).get(
                self.sms_plan_price_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "plan_id")
        assert hasattr(result, "currency")
        assert hasattr(result, "rate_per_sms")
        assert hasattr(result, "cost")
        assert hasattr(result, "tax_percentage")
        assert hasattr(result, "tax_amount")
        assert hasattr(result, "discount_percentage")
        assert hasattr(result, "discount_amount")
        assert hasattr(result, "payable_amount")
        assert hasattr(result, "is_active")
        assert hasattr(result, "activated_by")
        assert hasattr(result, "effective_date")
        assert hasattr(result, "expiration_date")
        assert hasattr(result, "created_by")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")
