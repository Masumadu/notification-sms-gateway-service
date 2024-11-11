from unittest import mock

import pytest
from quantum_notify_auth.util import AccountRoleEnum

from app.api.api_v1.endpoints.sms_view import sms_base_url
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
class TestSmsView(BaseTestCase):
    @pytest.mark.view
    def test_send_single_sms(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id),
                role=AccountRoleEnum.user.value,
            )
            response = test_client.post(
                f"{sms_base_url}",
                headers=self.headers,
                json=self.sms_test_data.send_sms_test_data,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_all_single_sms(self, mock_service_request, test_app):
        mock_service_request.return_value = self.user_service_find_user(
            user_id=str(self.sms_model.user_id), role=AccountRoleEnum.user.value
        )
        with test_app as test_client:
            response = test_client.get(
                f"{sms_base_url}",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_single_sms(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(
                f"{sms_base_url}/{self.sms_model.id}",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_send_sms_with_template(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.post(
                f"{sms_base_url}/template",
                headers=self.headers,
                json=self.sms_test_data.send_sms_with_template_test_data,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)
        