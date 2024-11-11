import pytest

from app.models import SmsGroupModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestSmsGroupModel(BaseTestCase):
    @pytest.mark.model
    def test_sms_group_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(SmsGroupModel).get(self.sms_group_model.id)
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "user_id")
        assert hasattr(result, "name")
        assert hasattr(result, "description")
        assert hasattr(result, "created_by")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_by")
        assert hasattr(result, "deleted_at")
