import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import SmsPlanPriceModel
from tests.base_test_case import BaseTestCase


class TestSmsPlanController(BaseTestCase):
    @pytest.mark.controller
    def test_create_price(self, test_app):
        result = self.sms_plan_price_controller.create_price(
            auth_user=self.mock_decode_token(self.sms_plan_price_model.id),
            obj_data=self.sms_plan_price_test_data.create_sms_price_test_data,
        )
        assert result
        assert isinstance(result, SmsPlanPriceModel)

    @pytest.mark.controller
    def test_create_price_plan_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.sms_plan_price_controller.create_price(
                auth_user=self.mock_decode_token(self.sms_plan_price_model.id),
                obj_data={"plan_id": str(uuid.uuid4()), "price": 200},
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_activate_price(self, test_app):
        result = self.sms_plan_price_controller.activate_price(
            auth_user=self.mock_decode_token(self.sms_plan_model.id),
            obj_id=self.sms_plan_price_model.id,
        )
        assert result
        assert isinstance(result, SmsPlanPriceModel)

    @pytest.mark.controller
    def test_activate_price_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_plan_price_controller.activate_price(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_get_price(self, test_app):
        result = self.sms_plan_price_controller.get_price(
            auth_user=self.mock_decode_token(self.sms_plan_model.id),
            obj_id=self.sms_plan_price_model.id,
        )
        assert result
        assert isinstance(result, SmsPlanPriceModel)

    @pytest.mark.controller
    def test_get_price_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_plan_price_controller.get_price(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_get_all_prices(self, test_app):
        result = self.sms_plan_price_controller.get_all_prices(pagination=Params())
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_create_price_invalid_plan_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.sms_plan_repository.update_by_id(
                obj_id=self.sms_plan_model.id, obj_in={"max_sms": None}
            )
            data = self.sms_plan_price_test_data.create_sms_price_test_data.copy()
            data["rate_per_sms"] = data.pop("cost")
            self.sms_plan_price_controller.create_price(
                auth_user=self.mock_decode_token(self.sms_plan_price_model.id),
                obj_data=data,
            )
        assert exception.value.status_code == 400
