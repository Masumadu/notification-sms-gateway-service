import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import SmsPlanModel
from tests.base_test_case import BaseTestCase


class TestSmsPlanController(BaseTestCase):
    @pytest.mark.controller
    def test_create_plan(self, test_app):
        result = self.sms_plan_controller.create_plan(
            auth_user=self.mock_decode_token(self.sms_plan_model.id),
            obj_data=self.sms_plan_test_data.create_sms_plan_test_data,
        )
        assert result
        assert isinstance(result, SmsPlanModel)

    @pytest.mark.controller
    def test_get_all_plans(self, test_app):
        result = self.sms_plan_controller.get_all_plans(pagination=Params())
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_plan(self, test_app):
        result = self.sms_plan_controller.get_plan(
            auth_user=self.mock_decode_token(self.sms_plan_model.id),
            obj_id=self.sms_plan_model.id,
        )
        assert result
        assert isinstance(result, SmsPlanModel)

    @pytest.mark.controller
    def test_get_plan_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_plan_controller.get_plan(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_update_plan(self, test_app):
        result = self.sms_plan_controller.update_plan(
            obj_data=self.sms_plan_test_data.update_sms_plan_test_data,
        )
        assert result
        assert isinstance(result, SmsPlanModel)

    @pytest.mark.controller
    def test_update_plan_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_plan_controller.update_plan(
                obj_data={
                    "plan_id": uuid.uuid4(),
                    "name": "Gold Plan",
                    "description": "Plan is suitable for businesses and organizations",
                    "max_sms": 2000,
                },
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_activate_plan(self, test_app):
        result = self.sms_plan_controller.activate_plan(
            auth_user=self.mock_decode_token(self.sms_plan_model.id),
            obj_data={"plan_id": self.sms_plan_model.id},
        )
        assert result
        assert isinstance(result, SmsPlanModel)

    @pytest.mark.controller
    def test_activate_plan_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_plan_controller.activate_plan(
                auth_user=self.mock_decode_token(self.sms_plan_model.id),
                obj_data={"plan_id": str(uuid.uuid4())},
            )
        assert not_found.value.status_code == 404
