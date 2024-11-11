import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import SmsProviderModel
from tests.base_test_case import BaseTestCase


class TestSmsProviderController(BaseTestCase):
    @pytest.mark.controller
    def test_create_provider(self, test_app):
        result = self.sms_provider_controller.add_provider_code(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            obj_data=self.sms_provider_test_data.create_provider,
        )

        assert result
        assert isinstance(result, SmsProviderModel)

    @pytest.mark.controller
    def test_get_all_codes(self, test_app):
        result = self.sms_provider_controller.get_all_codes(
            query_params={},
            page_params=Params(),
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_delete_code(self, test_app):
        result = self.sms_provider_controller.delete_code(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            obj_id=self.sms_provider_model.code,
        )
        assert result is None

    @pytest.mark.controller
    def test_delete_code_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_provider_controller.delete_code(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id="code",
            )
        assert not_found.value.status_code == 404
