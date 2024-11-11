from unittest import mock

import pytest
from quantum_notify_auth.util import AccountRoleEnum

from app.api.api_v1.endpoints import plan_subscription_base_url
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
class TestSmsPlanView(BaseTestCase):
    @pytest.mark.view
    def test_get_all_plan_subscriptions(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_plan_subscription_model.user_id),
                role=AccountRoleEnum.user.value,
            )
            response = test_client.get(
                f"{plan_subscription_base_url}/all", headers=self.headers
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_user_plan_subscription(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_plan_subscription_model.user_id),
                role=AccountRoleEnum.user.value,
            )
            response = test_client.get(
                f"{plan_subscription_base_url}/user", headers=self.headers
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_subscribe(self, mock_service_request, test_app):
        with test_app as test_client:
            self.sms_plan_repository.update_by_id(
                obj_id=self.sms_plan_model.id, obj_in={"is_active": True}
            )
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_plan_subscription_model.user_id),
                role=AccountRoleEnum.user.value,
            )
            response = test_client.post(
                f"{plan_subscription_base_url}/subscribe",
                headers=self.headers,
                json=self.sms_plan_subscription_test_data.new(),
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_unsubscribe(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_plan_subscription_model.user_id),
                role=AccountRoleEnum.user.value,
            )
            response = test_client.patch(
                f"{plan_subscription_base_url}/unsubscribe/{self.sms_plan_subscription_model.id}",  # noqa
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)
