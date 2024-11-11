import uuid

import pytest

from tests.base_test_case import BaseTestCase


class TestSmsCallbackController(BaseTestCase):
    @pytest.mark.controller
    def test_wire_pick(self, test_app):
        result = self.callback_controller.wire_pick(
            obj_data=self.sms_callback_test_data.wirepick(
                msg_id=self.sms_provider_report_model.message_id
            ),
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_wire_pick_notfound_exc(self, test_app, caplog):
        self.callback_controller.wire_pick(
            obj_data=self.sms_callback_test_data.wirepick(msg_id=str(uuid.uuid4())),
        )
        assert "not found" in caplog.text

    @pytest.mark.controller
    def test_npontu(self, test_app):
        result = self.callback_controller.npontu(
            obj_data=self.sms_callback_test_data.npontu(
                msg_id=self.sms_provider_report_model.message_id
            ),
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_npontu_notfound_exc(self, test_app, caplog):
        self.callback_controller.npontu(
            obj_data=self.sms_callback_test_data.npontu(msg_id=str(uuid.uuid4())),
        )
        assert "not found" in caplog.text
