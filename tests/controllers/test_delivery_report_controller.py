import pytest
from fastapi_pagination import Params

from tests.base_test_case import BaseTestCase


class TestDeliveryReportController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_delivery_report(self, test_app):
        result = self.sms_delivery_report_controller.get_all_delivery_report(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            query_params={},
            page_params=Params(),
        )

        assert result
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_provider_report(self, test_app):
        result = self.sms_delivery_report_controller.get_provider_report(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            query_params={},
            page_params=Params(),
        )

        assert result
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_all_provider_report(self, test_app):
        result = self.sms_delivery_report_controller.get_all_provider_report(
            auth_user=self.mock_decode_token(self.sms_provider_report_model.created_by),
            query_params={},
        )

        assert result
        assert isinstance(result, list)
