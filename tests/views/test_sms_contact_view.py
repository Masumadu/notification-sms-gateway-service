from unittest import mock

import pytest
from quantum_notify_auth.util import AccountRoleEnum

from app.api.api_v1.endpoints.sms_contact_view import sms_contact_base_url
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
class TestSmsContactView(BaseTestCase):
    @pytest.mark.view
    def test_create_contact(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.post(
                f"{sms_contact_base_url}",
                headers=self.headers,
                json=self.sms_contact_test_data.create_contact_test_data,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_all_contact(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(f"{sms_contact_base_url}", headers=self.headers)
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_single_contact(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(
                f"{sms_contact_base_url}/{self.sms_contact_model.id}",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_update_contact(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.patch(
                f"{sms_contact_base_url}",
                headers=self.headers,
                json={
                    "contact_id": str(self.sms_contact_model.id),
                    "first_name": "string",
                },
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_delete_contact(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.bulk_sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.delete(
                f"{sms_contact_base_url}/{self.sms_contact_model.id}",
                headers=self.headers,
            )
        assert response.status_code == 204
        assert response.content == b""
