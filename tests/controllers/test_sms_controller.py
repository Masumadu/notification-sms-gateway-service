import uuid
from unittest import mock

import pytest
from fastapi_pagination import Page, Params
from quantum_notify_auth.exceptions import AppException

from app.models import SmsModel
from app.producer import KafkaPublisher
from app.services import RedisService
from tests.base_test_case import BaseTestCase


class TestSmsController(BaseTestCase):
    @pytest.mark.controller
    def test_send_sms(self, test_app):
        result = self.sms_controller.send_sms(
            auth_user=self.user_service_find_user(user_id=self.sms_model.user_id).json(),
            obj_data=self.sms_test_data.send_sms(sender=self.sender_id_model.sender),
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_send_sms_batch(self, test_app):
        result = self.sms_controller.send_sms(
            auth_user=self.user_service_find_user(user_id=self.sms_model.user_id).json(),
            obj_data=self.sms_test_data.send_sms_batch(
                sender=self.sender_id_model.sender
            ),
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_send_odoo_sms(self, test_app):
        result = self.sms_controller.send_odoo_sms(
            auth_user=self.user_service_find_user(user_id=self.sms_model.user_id).json(),
            obj_data=self.sms_test_data.send_sms_odoo(
                sender=self.sender_id_model.sender
            ),
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_send_odoo_sms_duplication(self, test_app):
        with pytest.raises(AppException.ResourceExistException) as duplicate_error:
            self.sms_controller.send_odoo_sms(
                auth_user=self.user_service_find_user(
                    user_id=self.sms_model.user_id
                ).json(),
                obj_data=self.sms_test_data.send_sms_odoo(
                    sender=self.sender_id_model.sender,
                    id_=self.sms_recipient_request_model.request_id,
                ),
            )
        assert duplicate_error.value.status_code == 409

    @pytest.mark.controller
    def test_get_all_sms(self, test_app):
        result = self.sms_controller.get_all_sms(
            auth_user=self.mock_decode_token(self.sms_model.user_id),
            page_params=Params(),
            query_params={},
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_sms(self, test_app):
        result = self.sms_controller.get_sms(obj_id=self.sms_model.id)
        assert result
        assert isinstance(result, SmsModel)

    @pytest.mark.controller
    def test_get_sms_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_controller.get_sms(obj_id=str(uuid.uuid4()))
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_get_sms_task(self, test_app):
        result = self.sms_controller.get_sms_batches(
            sms_id=self.sms_model.id, page_params=Params()
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_sms_recipients(self, test_app):
        result = self.sms_controller.get_sms_recipients(
            sms_id=self.sms_model.id, page_params=Params()
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_recipient_message(self, test_app):
        result = self.sms_controller.get_recipient_messages(
            phone=self.sms_recipient_model.phone, page_params=Params(), query_params={}
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_validate_sms_limit(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            with mock.patch.object(RedisService, "get") as redis_mock:
                redis_mock.return_value = 100
                self.sms_controller.validate_sms_limit(
                    obj_data={"user_id": str(uuid.uuid4())}
                )
        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_sender_redis_exception(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            with mock.patch.object(RedisService, "get") as redis_mock:
                self.sender_id_repository.update_by_id(
                    obj_id=self.sender_id_model.id, obj_in={"is_active": False}
                )
                redis_mock.side_effect = self.mock_redis_exception
                self.sms_controller.validate_sender(
                    user_id=self.sender_id_model.user_id,
                    sender=self.sender_id_model.sender,
                )
        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_kafka_exception(self, test_app):
        with mock.patch.object(KafkaPublisher, "publish_to_kafka") as kafka_mock:
            kafka_mock.side_effect = self.mock_kafka_exception
            result = self.sms_controller.send_sms(
                auth_user=self.user_service_find_user(
                    user_id=self.sms_model.user_id
                ).json(),
                obj_data=self.sms_test_data.send_sms_batch(
                    sender=self.sender_id_model.sender
                ),
            )
        assert result
        assert isinstance(result, dict)
