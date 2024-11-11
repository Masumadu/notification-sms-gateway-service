import pytest

from app.models import SmsContactModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestSmsContactModel(BaseTestCase):
    @pytest.mark.model
    def test_sms_contact_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(SmsContactModel).get(self.sms_contact_model.id)
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "user_id")
        assert hasattr(result, "group_id")
        assert hasattr(result, "first_name")
        assert hasattr(result, "last_name")
        assert hasattr(result, "phone")
        assert hasattr(result, "created_by")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_by")
        assert hasattr(result, "deleted_at")
