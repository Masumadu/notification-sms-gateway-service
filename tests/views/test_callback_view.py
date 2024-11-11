from unittest import mock

import pytest
from quantum_notify_auth.util import AccountRoleEnum

from app.api.api_v1.endpoints import callback_base_url
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
class TestCallbackView(BaseTestCase):
    @pytest.mark.view
    def test_wirepick(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id),
                role=AccountRoleEnum.user.value,
            )
            response = test_client.post(
                f"{callback_base_url}/wirepick",
                headers=self.headers,
                json=self.sms_callback_test_data.wirepick(
                    msg_id=self.sms_provider_report_model.message_id
                ),
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_npontu(self, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.sms_model.user_id),
                role=AccountRoleEnum.user.value,
            )
            response = test_client.post(
                f"{callback_base_url}/npontu",
                headers=self.headers,
                json=self.sms_callback_test_data.npontu(
                    msg_id=self.sms_provider_report_model.message_id
                ),
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)
