from unittest import mock

import pytest
from quantum_notify_auth.util import AccountRoleEnum

from app.api.api_v1.endpoints.sms_route_view import sms_route_base_url
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
class TestSmsRouteView(BaseTestCase):
    @pytest.mark.view
    def test_add_route(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id),
                role=AccountRoleEnum.super_admin.value,
            )
            response = test_client.post(
                f"{sms_route_base_url}",
                headers=self.headers,
                json=self.sms_route_test_data.new_route_test_data,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_all_routes(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(
                f"{sms_route_base_url}",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, list)

    @pytest.mark.view
    def test_update_route(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_sender_id_model.user_id),
                role=AccountRoleEnum.super_admin.value,
            )
            response = test_client.patch(
                f"{sms_route_base_url}/{self.sms_route_model.id}",
                headers=self.headers,
                json=self.sms_route_test_data.existing_sms_route,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.yt
    def test_delete_route(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_sender_id_model.user_id),
                role=AccountRoleEnum.super_admin.value,
            )
            response = test_client.delete(
                f"{sms_route_base_url}/{self.sms_route_model.id}",
                headers=self.headers,
            )
        assert response.status_code == 204
        assert response.content == b""

    @pytest.mark.view
    def test_reset_route(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_sender_id_model.user_id),
                role=AccountRoleEnum.super_admin.value,
            )
            response = test_client.patch(
                f"{sms_route_base_url}/{self.sms_route_model.recipient}/{self.sms_route_model.message_type}/order",  # noqa
                headers=self.headers,
                json=self.sms_route_test_data.reset_route_test_data,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, list)

    @pytest.mark.view
    def test_route_gateway(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_sender_id_model.user_id),
                role=AccountRoleEnum.super_admin.value,
            )
            response = test_client.get(
                f"{sms_route_base_url}/recipient/gateway",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)
