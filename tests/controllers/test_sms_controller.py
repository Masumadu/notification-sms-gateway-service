import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import SmsDeliveryReportModel, SmsModel
from tests.base_test_case import BaseTestCase


class TestSmsController(BaseTestCase):
    @pytest.mark.controller
    def test_send_sms(self, test_app):
        result = self.sms_controller.send_sms(
            auth_user=self.mock_decode_token(self.sms_model.user_id),
            obj_data=self.sms_test_data.send_sms_test_data,
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_get_all_sms(self, test_app):
        result = self.sms_controller.get_all_sms(
            auth_user=self.mock_decode_token(self.sms_model.user_id),
            query_params={},
            page_params=Params(),
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_sms(self, test_app):
        result = self.sms_controller.get_sms(obj_id=self.sms_model.id)
        assert result
        assert isinstance(result, SmsModel)

    @pytest.mark.controller
    def test_get_sms_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_controller.get_sms(
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_send_sms_with_template(self, test_app):
        result = self.sms_controller.send_sms_with_template(
            auth_user=self.mock_decode_token(self.sms_model.user_id),
            obj_data=self.sms_test_data.send_sms_with_template_test_data,
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_create_sms_record(self, test_app):
        result = self.sms_controller.create_sms_record(
            user_id=self.sms_model.user_id,
            obj_data=self.sms_test_data.create_sms_record_test_data,
        )
        assert result
        assert isinstance(result, SmsModel)

    @pytest.mark.controller
    def test_create_delivery_record(self, test_app):
        result = self.sms_controller.create_delivery_record(
            user_id=self.sms_model.user_id, sms_id=self.sms_model.id
        )
        assert result
        assert isinstance(result, SmsDeliveryReportModel)

    @pytest.mark.controller
    def test_create_task(self, test_app):
        result = self.sms_controller.create_task(
            obj_data=self.sms_test_data.create_task_test_data,
            report_id=self.sms_delivery_report_model.id,
            user_id=self.sms_model.user_id,
        )
        assert result is None
