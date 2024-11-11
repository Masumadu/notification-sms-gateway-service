import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import SmsPlanDiscountModel
from tests.base_test_case import BaseTestCase


class TestSmsPlanDiscountController(BaseTestCase):
    @pytest.mark.controller
    def test_create_discount(self, test_app):
        result = self.sms_plan_discount_controller.create_discount(
            auth_user=self.mock_decode_token(self.sms_plan_model.id),
            obj_data=self.sms_plan_discount_test_data.create_sms_discount_test_data,
        )
        assert result
        assert isinstance(result, SmsPlanDiscountModel)

    @pytest.mark.controller
    def test_get_all_discounts(self, test_app):
        result = self.sms_plan_discount_controller.get_all_discounts(pagination=Params())
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_discount(self, test_app):
        result = self.sms_plan_discount_controller.get_discount(
            auth_user=self.mock_decode_token(self.sms_plan_discount_model.id),
            obj_id=self.sms_plan_discount_model.id,
        )
        assert result
        assert isinstance(result, SmsPlanDiscountModel)

    @pytest.mark.controller
    def test_get_discount_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_plan_discount_controller.get_discount(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_activate_discount(self, test_app):
        self.sms_plan_price_repository.update_by_id(
            obj_id=self.sms_plan_price_model.id, obj_in={"is_active": True}
        )
        result = self.sms_plan_discount_controller.activate_discount(
            auth_user=self.mock_decode_token(self.sms_plan_discount_model.id),
            obj_data={"discount_id": self.sms_plan_discount_model.id},
        )
        assert result
        assert isinstance(result, SmsPlanDiscountModel)

    @pytest.mark.controller
    def test_deactivate_discount(self, test_app):
        self.sms_plan_price_repository.update_by_id(
            obj_id=self.sms_plan_price_model.id, obj_in={"is_active": True}
        )
        result = self.sms_plan_discount_controller.deactivate_discount(
            auth_user=self.mock_decode_token(self.sms_plan_discount_model.id),
            obj_id=self.sms_plan_discount_model.id,
        )
        assert result
        assert isinstance(result, SmsPlanDiscountModel)

    @pytest.mark.controller
    def test_activate_discount_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_plan_discount_controller.activate_discount(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data={"discount_id": str(uuid.uuid4())},
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_deactivate_discount_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_plan_discount_controller.deactivate_discount(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_deactivate_discount_price_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.sms_plan_discount_controller.activate_discount(
                auth_user=self.mock_decode_token(self.sms_plan_discount_model.id),
                obj_data={"discount_id": self.sms_plan_discount_model.id},
            )
        assert exception.value.status_code == 404
