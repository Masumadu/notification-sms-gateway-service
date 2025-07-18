import pytest

from app.models import RecipientRequestModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestRecipientRequestModel(BaseTestCase):
    @pytest.mark.model
    def test_recipient_request_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(RecipientRequestModel).get(
                self.sms_recipient_request_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "recipient_id")
        assert hasattr(result, "request_id")
        assert hasattr(result, "is_processed")
        assert hasattr(result, "created_at")
        assert hasattr(result, "created_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_at")
        assert hasattr(result, "deleted_by")
