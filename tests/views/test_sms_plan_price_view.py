from unittest import mock

import pytest
from quantum_notify_auth.util import AccountRoleEnum

from app.api.api_v1.endpoints.sms_plan_price_view import sms_plan_price_base_url
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
class TestSmsPlanPriceView(BaseTestCase):
    @pytest.mark.view
    def test_create_price(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            data = self.sms_plan_price_test_data.create_sms_price_test_data.copy()
            data["rate_per_sms"] = data.pop("cost")
            response = test_client.post(
                f"{sms_plan_price_base_url}/create/price",
                headers=self.headers,
                json=data,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_price(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(
                f"{sms_plan_price_base_url}/{self.sms_plan_price_model.id}",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_all_prices(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(
                f"{sms_plan_price_base_url}/all",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_activate_price(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.post(
                f"{sms_plan_price_base_url}/price/activate/{self.sms_plan_price_model.id}",
                headers=self.headers,
                json=self.sms_plan_price_test_data.existing_sms_price_test_data,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)
