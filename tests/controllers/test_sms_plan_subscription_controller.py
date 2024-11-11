import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import SmsPlanSubscriptionModel
from tests.base_test_case import BaseTestCase


class TestSmsPlanSubscriptionController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_plan_subscriptions(self, test_app):
        result = self.sms_plan_subscription_controller.get_all_plan_subscriptions(
            page_params=Params(),
            query_params={},
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_plan_subscription(self, test_app):
        result = self.sms_plan_subscription_controller.get_plan_subscription(
            auth_user=self.mock_decode_token(self.sms_plan_subscription_model.user_id),
            page_params=Params(),
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_subscribe(self, test_app):
        self.sms_plan_repository.update_by_id(
            obj_id=self.sms_plan_model.id, obj_in={"is_active": True}
        )
        result = self.sms_plan_subscription_controller.subscribe(
            auth_user=self.mock_decode_token(self.sms_model.id),
            obj_data=self.sms_plan_subscription_test_data.new(),
        )
        assert result
        assert isinstance(result, SmsPlanSubscriptionModel)

    @pytest.mark.controller
    def test_subscribe_plan_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_plan_subscription_controller.subscribe(
                auth_user=self.mock_decode_token(self.sms_model.id),
                obj_data=self.sms_plan_subscription_test_data.new(str(uuid.uuid4())),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_unsubscribe(self, test_app):
        result = self.sms_plan_subscription_controller.unsubscribe(
            auth_user=self.mock_decode_token(self.sms_plan_subscription_model.user_id),
            subscription_id=self.sms_plan_subscription_model.id,
        )
        assert result
        assert isinstance(result, SmsPlanSubscriptionModel)

    @pytest.mark.controller
    def test_unsubscribe_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_plan_subscription_controller.unsubscribe(
                auth_user=self.mock_decode_token(
                    self.sms_plan_subscription_model.user_id
                ),
                subscription_id=uuid.uuid4(),
            )
        assert not_found.value.status_code == 404
