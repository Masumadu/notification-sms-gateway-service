import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import SmsGroupModel
from tests.base_test_case import BaseTestCase


class TestSmsGroupController(BaseTestCase):
    @pytest.mark.controller
    def test_create_group(self, test_app):
        result = self.sms_group_controller.create_group(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            obj_data=self.sms_group_test_data.create_sms_group_test_data,
        )

        assert result
        assert isinstance(result, SmsGroupModel)

    @pytest.mark.controller
    def test_get_all_groups(self, test_app):
        result = self.sms_group_controller.get_all_groups(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            query_params={},
            page_params=Params(),
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_group(self, test_app):
        result = self.sms_group_controller.get_group(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            obj_id=self.sms_group_model.id,
        )
        assert result
        assert isinstance(result, SmsGroupModel)

    @pytest.mark.controller
    def test_get_group_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_group_controller.get_group(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_update_group(self, test_app):
        result = self.sms_group_controller.update_group(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            obj_data={
                "group_id": self.sms_group_model.id,
                "name": "update sms_group_1",
                "description": "Update Sms group for sending administrator sms",
            },
        )
        assert result
        assert isinstance(result, SmsGroupModel)

    @pytest.mark.controller
    def test_update_group_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_group_controller.update_group(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data={
                    "group_id": str(uuid.uuid4()),
                    "name": "update sms_group_1",
                    "description": "Update Sms group for sending administrator sms",
                },
            )

        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_delete_group(self, test_app):
        result = self.sms_group_controller.delete_group(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            obj_id=self.sms_group_model.id,
        )
        assert result is None

    @pytest.mark.controller
    def test_delete_group_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_group_controller.delete_group(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404
