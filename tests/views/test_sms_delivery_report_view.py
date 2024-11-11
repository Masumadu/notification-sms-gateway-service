from unittest import mock

import pytest
from quantum_notify_auth.util import AccountRoleEnum

from app.api.api_v1.endpoints.sms_delivery_report_view import (
    sms_delivery_report_base_url,
)
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
class TestSmsDeliveryReportView(BaseTestCase):
    @pytest.mark.view
    def test_get_delivery_report(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(
                f"{sms_delivery_report_base_url}/delivery",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_provider_report(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id), role=AccountRoleEnum.user.value
            )
            response = test_client.get(
                f"{sms_delivery_report_base_url}/provider",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_delivery_admin_report(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_sender_id_model.user_id),
                role=AccountRoleEnum.super_admin.value,
            )
            response = test_client.get(
                f"{sms_delivery_report_base_url}/delivery",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_provider_admin_report(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_sender_id_model.user_id),
                role=AccountRoleEnum.super_admin.value,
            )
            response = test_client.get(
                f"{sms_delivery_report_base_url}/provider",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_all_provider_report(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id),
                role=AccountRoleEnum.super_admin.value,
            )
            response = test_client.get(
                f"{sms_delivery_report_base_url}/provider/all",
                headers=self.headers,
            )
        response_data = response.json()
        assert response.status_code == 200
        assert isinstance(response_data, list)

    @pytest.mark.view
    def test_download_provider_report(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id),
                role=AccountRoleEnum.super_admin.value,
            )
            response = test_client.get(
                f"{sms_delivery_report_base_url}/provider/download",
                headers=self.headers,
            )
        assert (
            response.headers["Content-Type"]
            == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )  # noqa
        assert response.status_code == 200
