import uuid

import pytest

from app.core.exceptions import AppException
from app.models import SmsRouteModel
from tests.base_test_case import BaseTestCase


class TestSmsRouteController(BaseTestCase):
    @pytest.mark.controller
    def test_create_route(self, test_app):
        result = self.sms_route_controller.add_route(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            obj_data=self.sms_route_test_data.new_route_test_data,
        )

        assert result
        assert isinstance(result, SmsRouteModel)

    @pytest.mark.controller
    def test_get_all_routes(self, test_app):
        result = self.sms_route_controller.get_all_routes(query_params={})
        assert result
        assert isinstance(result, list)

    @pytest.mark.controller
    def test_update_route(self, test_app):
        result = self.sms_route_controller.update_route(
            route_id=self.sms_route_model.id,
            obj_data=self.sms_route_test_data.update_route_test_data,
        )
        assert result
        assert isinstance(result, SmsRouteModel)

    @pytest.mark.controller
    def test_update_route_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_route_controller.update_route(
                route_id=uuid.uuid4(),
                obj_data=self.sms_route_test_data.update_route_test_data,
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_delete_route(self, test_app):
        result = self.sms_route_controller.delete_route(
            auth_user=self.mock_decode_token(self.sms_group_model.user_id),
            route_id=self.sms_route_model.id,
        )
        assert result is None

    @pytest.mark.controller
    def test_delete_route_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_route_controller.delete_route(
                auth_user=self.mock_decode_token(self.sms_model.user_id),
                route_id=uuid.uuid4(),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_reset_route(self, test_app):
        result = self.sms_route_controller.reset_route(
            recipient=self.sms_route_model.recipient,
            message_type=self.sms_route_model.message_type,
            obj_data=self.sms_route_test_data.reset_route_test_data,
        )
        assert result
        assert isinstance(result, list)

    @pytest.mark.controller
    def test_route_gateway(self, test_app):
        result = self.sms_route_controller.route_gateway()
        assert result
        assert isinstance(result, dict)
