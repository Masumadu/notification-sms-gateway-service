import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import SmsContactModel
from tests.base_test_case import BaseTestCase


class TestSmsContactController(BaseTestCase):
    @pytest.mark.controller
    def test_create_contact(self, test_app):
        result = self.sms_contact_controller.create_contact(
            auth_user=self.mock_decode_token(self.sms_contact_model.user_id),
            obj_data=self.sms_contact_test_data.create_contact_test_data,
        )
        assert result
        assert isinstance(result, SmsContactModel)

    @pytest.mark.controller
    def test_get_all_contact(self, test_app):
        result = self.sms_contact_controller.get_all_contact(
            auth_user=self.mock_decode_token(self.sms_contact_model.user_id),
            query_params={},
            page_params=Params(),
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_single_contact(self, test_app):
        result = self.sms_contact_controller.get_single_contact(
            auth_user=self.mock_decode_token(self.sms_contact_model.user_id),
            obj_id=self.sms_contact_model.id,
        )
        assert result
        assert isinstance(result, SmsContactModel)

    @pytest.mark.controller
    def test_get_single_contact_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_contact_controller.get_single_contact(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_update_contact(self, test_app):
        result = self.sms_contact_controller.update_contact(
            auth_user=self.mock_decode_token(self.sms_contact_model.user_id),
            obj_data={
                "contact_id": self.sms_contact_model.id,
                "first_name": "string",
                "last_name": "string",
                "phone": "string",
            },
        )
        assert result
        assert isinstance(result, SmsContactModel)

    @pytest.mark.controller
    def test_update_contact_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_contact_controller.update_contact(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data={
                    "contact_id": str(uuid.uuid4()),
                    "first_name": "string",
                    "last_name": "string",
                    "phone": "string324255",
                },
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_delete_contact(self, test_app):
        result = self.sms_contact_controller.delete_contact(
            auth_user=self.mock_decode_token(self.sms_contact_model.user_id),
            obj_id=self.sms_contact_model.id,
        )
        assert result is None

    @pytest.mark.controller
    def test_delete_contact_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_contact_controller.delete_contact(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404
