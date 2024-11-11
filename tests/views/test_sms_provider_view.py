from unittest import mock

import pytest
from quantum_notify_auth.util import AccountRoleEnum

from app.api.api_v1.endpoints import provider_base_url
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
class TestSmsProviderView(BaseTestCase):
    @pytest.mark.view
    def test_create_provider(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.post(
                f"{provider_base_url}",
                headers=self.headers,
                json={"name": "vodafone", "prefix": "020", "country": "ghana"},
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_all_codes(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(f"{provider_base_url}", headers=self.headers)
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_delete_code(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.delete(
                f"{provider_base_url}/{self.sms_provider_model.code}",
                headers=self.headers,
            )
        assert response.status_code == 204
        assert response.content == b""
