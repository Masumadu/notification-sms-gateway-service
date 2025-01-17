import pytest

from tests.base_test_case import BaseTestCase


class TestSmsBatchController(BaseTestCase):
    @pytest.mark.controller
    def test_create_sms_batch(self, test_app):
        result = self.sms_batch_controller.create_sms_batch(
            obj_data=self.sms_test_data.sms_batch, metadata={}
        )
        assert result is None
