from unittest import mock

import pytest
from quantum_notify_auth.util import AccountRoleEnum

from app.api.api_v1.endpoints.sms_plan_discount_view import sms_plan_discount_base_url
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
class TestSmsPlanDiscountView(BaseTestCase):
    @pytest.mark.view
    def test_create_discount(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.post(
                f"{sms_plan_discount_base_url}",
                headers=self.headers,
                json=self.sms_plan_discount_test_data.create_sms_discount_test_data,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_discount(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(
                f"{sms_plan_discount_base_url}/{self.sms_plan_discount_model.id}",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_all_discounts(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(
                f"{sms_plan_discount_base_url}/all", headers=self.headers
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_activate_discount(self, mock_service_request, test_app):
        with test_app as test_client:
            self.sms_plan_price_repository.update_by_id(
                obj_id=self.sms_plan_price_model.id, obj_in={"is_active": True}
            )
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.patch(
                f"{sms_plan_discount_base_url}/activate",
                headers=self.headers,
                json={"discount_id": str(self.sms_plan_discount_model.id)},
            )

        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_deactivate_discount(self, mock_service_request, test_app):
        with test_app as test_client:
            self.sms_plan_price_repository.update_by_id(
                obj_id=self.sms_plan_price_model.id, obj_in={"is_active": True}
            )
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.patch(
                f"{sms_plan_discount_base_url}/deactivate/{self.sms_plan_discount_model.id}",
                headers=self.headers,
            )

        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)
