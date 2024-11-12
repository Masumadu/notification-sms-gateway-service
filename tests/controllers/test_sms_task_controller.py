import pytest

from tests.base_test_case import BaseTestCase


class TestSmsTaskController(BaseTestCase):
    @pytest.mark.controller
    def test_create_sms_task(self, test_app):
        result = self.sms_task_controller.create_sms_task(
            sms_id=str(self.sms_model.id),
            obj_data=self.sms_test_data.sms_task,
        )
        assert result is None
