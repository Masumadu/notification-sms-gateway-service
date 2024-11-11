import uuid

import pytest
from fastapi_pagination import Page, Params

from app.constants import SenderIdStatusEnum
from app.core.exceptions import AppException
from app.models import SmsSenderIdModel
from tests.base_test_case import BaseTestCase


class TestSmsSenderIdController(BaseTestCase):
    @pytest.mark.controller
    def test_create_sender_id(self, test_app):
        result = self.sms_sender_id_controller.create_sender_id(
            auth_user=self.mock_decode_token(self.sms_sender_id_model.user_id),
            obj_data=self.sms_sender_id_test_data.create_sms_sender_id_test_data,
        )
        assert result
        assert isinstance(result, SmsSenderIdModel)

    @pytest.mark.controller
    def test_get_all_sender_id(self, test_app):
        result = self.sms_sender_id_controller.get_all_sender_id(
            page_params=Params(),
            auth_user=self.mock_decode_token(self.sms_sender_id_model.user_id),
            query_params={},
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_sender_id(self, test_app):
        result = self.sms_sender_id_controller.get_sender_id(
            obj_id=self.sms_sender_id_model.id,
        )
        assert result
        assert isinstance(result, SmsSenderIdModel)

    @pytest.mark.controller
    def test_get_sender_id_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_sender_id_controller.get_sender_id(
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_delete_sender_id(self, test_app):
        result = self.sms_sender_id_controller.delete_sender_id(
            auth_user=self.mock_decode_token(self.sms_model.user_id),
            obj_id=self.sms_sender_id_model.id,
        )
        assert result is None

    @pytest.mark.controller
    def test_delete_sender_id_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_sender_id_controller.delete_sender_id(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_validate_sender_id(self, test_app):
        result = self.sms_sender_id_controller.validate_sender_id(
            filter_param={
                "user_id": str(self.sms_model.user_id),
                "id": self.sms_sender_id_model.id,
            }
        )
        assert result
        assert isinstance(result, SmsSenderIdModel)

    @pytest.mark.controller
    def test_validate_sender_id_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_sender_id_controller.validate_sender_id(
                filter_param={"user_id": str(uuid.uuid4()), "id": str(uuid.uuid4())}
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_validate_sender_id_not_approved_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.sms_sender_id_repository.update_by_id(
                obj_id=self.sms_sender_id_model.id,
                obj_in={"status": SenderIdStatusEnum.pending},
            )
            self.sms_sender_id_controller.validate_sender_id(
                filter_param={
                    "user_id": str(self.sms_model.user_id),
                    "id": self.sms_sender_id_model.id,
                }
            )
        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_approve_sender_id(self, test_app):
        result = self.sms_sender_id_controller.approve_sender_id(
            auth_user=self.mock_decode_token(self.sms_model.user_id),
            sender_id=self.sms_sender_id_model.id,
        )
        assert result
        assert isinstance(result, SmsSenderIdModel)

    @pytest.mark.controller
    def test_approve_sender_id_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_sender_id_controller.approve_sender_id(
                auth_user=self.mock_decode_token(self.sms_model.user_id),
                sender_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404
