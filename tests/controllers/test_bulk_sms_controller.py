import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import BulkSmsModel, SmsDeliveryReportModel
from tests.base_test_case import BaseTestCase


class TestBulkSmsController(BaseTestCase):
    @pytest.mark.controller
    def test_send_bulk_sms(self, test_app):
        result = self.bulk_sms_controller.send_bulk_sms(
            auth_user=self.mock_decode_token(self.bulk_sms_model.user_id),
            obj_data=self.bulk_sms_test_data.send_bulk_sms_test_data,
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_get_all_bulk_sms(self, test_app):
        result = self.bulk_sms_controller.get_all_bulk_sms(
            auth_user=self.mock_decode_token(self.bulk_sms_model.user_id),
            page_params=Params(),
            query_params={},
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_bulk_sms(self, test_app):
        result = self.bulk_sms_controller.get_bulk_sms(
            obj_id=self.bulk_sms_model.id,
        )
        assert result
        assert isinstance(result, BulkSmsModel)

    @pytest.mark.controller
    def test_get_bulk_sms_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.bulk_sms_controller.get_bulk_sms(obj_id=str(uuid.uuid4()))
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_send_bulk_sms_with_template(self, test_app):
        result = self.bulk_sms_controller.send_bulk_sms_with_template(
            auth_user=self.mock_decode_token(self.sms_model.user_id),
            obj_data=self.bulk_sms_test_data.send_bulk_sms_with_template,
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_send_bulk_sms_with_template_sender_notfound_exc(self, test_app):
        result = self.bulk_sms_controller.send_bulk_sms_with_template(
            auth_user=self.mock_decode_token(self.sms_model.user_id),
            obj_data=self.bulk_sms_test_data.send_bulk_sms_with_template_with_no_sender,
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_get_recipients(self, test_app):
        result = self.bulk_sms_controller.get_recipients(
            groups=self.bulk_sms_test_data.existing_bulk_sms_test_data.get("group_ids"),
        )
        assert result
        assert isinstance(result, list)

    @pytest.mark.controller
    def test_create_delivery_record(self, test_app):
        result = self.bulk_sms_controller.create_delivery_record(
            user_id=self.bulk_sms_model.user_id,
            sms_id=self.bulk_sms_model.id,
            recipients=self.bulk_sms_model.recipients,
        )
        assert result
        assert isinstance(result, SmsDeliveryReportModel)

    @pytest.mark.controller
    def test_create_task(self, test_app):
        result = self.bulk_sms_controller.create_task(
            obj_data=self.bulk_sms_test_data.create_task_test_data,
            sms_id=self.bulk_sms_model.id,
            user_id=self.bulk_sms_model.user_id,
        )
        assert result is None

    @pytest.mark.controller
    def test_send_bulk_sms_odoo_recipients(self, test_app):
        result = self.bulk_sms_controller.send_bulk_sms_to_odoo_recipients(
            auth_user=self.mock_decode_token(self.bulk_sms_model.user_id),
            obj_data=self.bulk_sms_test_data.send_bulk_sms_to_odoo_recipients,
        )
        assert result
        assert isinstance(result, dict)
