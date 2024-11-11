import os

import fakeredis
import pytest
from fastapi.testclient import TestClient

from app import constants, init_celery
from app.controllers.v1 import (
    BulkSmsController,
    CallbackController,
    SmsContactController,
    SmsController,
    SmsDeliveryReportController,
    SmsGroupController,
    SmsPlanController,
    SmsPlanDiscountController,
    SmsPlanPriceController,
    SmsPlanSubscriptionController,
    SmsProviderController,
    SmsRouteController,
    SmsSenderIdController,
    SmsTemplateController,
)
from app.core.database import Base, engine, get_db_session
from app.models import (
    BulkSmsModel,
    SmsContactModel,
    SmsDeliveryReportModel,
    SmsGroupModel,
    SmsModel,
    SmsPlanDiscountModel,
    SmsPlanModel,
    SmsPlanPriceModel,
    SmsPlanSubscriptionModel,
    SmsProviderModel,
    SmsProviderReportModel,
    SmsRouteModel,
    SmsSenderIdModel,
    SmsTemplateModel,
)
from app.repositories import (
    BulkSmsRepository,
    SmsContactRepository,
    SmsDeliveryReportRepository,
    SmsGroupRepository,
    SmsPlanDiscountRepository,
    SmsPlanPriceRepository,
    SmsPlanRepository,
    SmsPlanSubscriptionRepository,
    SmsProviderReportRepository,
    SmsProviderRepository,
    SmsRepository,
    SmsRouteRepository,
    SmsSenderIdRepository,
    SmsTemplateRepository,
)
from tests.data import (
    BulkSmsTestData,
    SmsCallbackTestData,
    SmsContactTestData,
    SmsDeliveryReportTestData,
    SmsGroupTestData,
    SmsPlanDiscountTestData,
    SmsPlanPriceTestData,
    SmsPlanSubscriptionTestData,
    SmsPlanTestData,
    SmsProviderTestData,
    SmsRouteTestData,
    SmsSenderIdTestData,
    SmsTemplateTestData,
    SmsTestData,
)
from tests.utils import MockSideEffects


@pytest.mark.usefixtures("app")
class BaseTestCase(MockSideEffects):
    @pytest.fixture
    def test_app(self, app, mocker):
        config_env = os.getenv("FASTAPI_CONFIG")
        assert config_env == constants.TESTING_ENVIRONMENT, "set FASTAPI_CONFIG=testing"
        self.access_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"  # noqa: E501
        self.refresh_token = self.access_token
        self.headers = {"Authorization": f"Bearer {self.access_token}"}
        Base.metadata.drop_all(bind=engine)
        test_client = TestClient(app)
        self.setup_test_data()
        self.setup_patches(mocker)
        self.instantiate_classes(redis_instance=self.redis)
        yield test_client
        Base.metadata.drop_all(bind=engine)

    def init_celery(self):
        return init_celery()

    def setup_test_data(self):
        Base.metadata.create_all(bind=engine)
        self.bulk_sms_test_data = BulkSmsTestData()
        self.sms_contact_test_data = SmsContactTestData()
        self.sms_test_data = SmsTestData()
        self.sms_template_test_data = SmsTemplateTestData()
        self.sms_group_test_data = SmsGroupTestData()
        self.sms_sender_id_test_data = SmsSenderIdTestData()
        self.sms_delivery_report_test_data = SmsDeliveryReportTestData()
        self.sms_plan_test_data = SmsPlanTestData()
        self.sms_plan_discount_test_data = SmsPlanDiscountTestData()
        self.sms_plan_price_test_data = SmsPlanPriceTestData()
        self.sms_route_test_data = SmsRouteTestData()
        self.sms_callback_test_data = SmsCallbackTestData()
        self.sms_group_model = SmsGroupModel(
            **self.sms_group_test_data.existing_sms_group_test_data
        )
        self.commit_data_model(self.sms_group_model)
        self.bulk_sms_model = BulkSmsModel(
            **self.bulk_sms_test_data.existing_bulk_sms_test_data
        )
        self.commit_data_model(self.bulk_sms_model)
        self.sms_contact_model = SmsContactModel(
            **self.sms_contact_test_data.existing_sms_contact_test_data
        )
        self.commit_data_model(self.sms_contact_model)
        self.sms_model = SmsModel(**self.sms_test_data.existing_sms_test_data)
        self.commit_data_model(self.sms_model)
        self.sms_sender_id_model = SmsSenderIdModel(
            **self.sms_sender_id_test_data.existing_sms_sender_id_test_data
        )
        self.commit_data_model(self.sms_sender_id_model)
        self.sms_template_model = SmsTemplateModel(
            **self.sms_template_test_data.existing_sms_template_test_data
        )
        self.commit_data_model(self.sms_template_model)
        self.sms_delivery_report_model = SmsDeliveryReportModel(
            **self.sms_delivery_report_test_data.existing_sms_delivery_report_test_data
        )
        self.bulk_sms_delivery_report_model = SmsDeliveryReportModel(
            **self.sms_delivery_report_test_data.existing_bulk_sms_delivery_report_test_data
        )
        self.commit_data_model(self.sms_delivery_report_model)
        self.commit_data_model(self.bulk_sms_delivery_report_model)
        self.sms_plan_model = SmsPlanModel(
            **self.sms_plan_test_data.existing_sms_plan_test_data
        )
        self.commit_data_model(self.sms_plan_model)
        self.sms_plan_price_model = SmsPlanPriceModel(
            **self.sms_plan_price_test_data.existing_sms_price_test_data
        )
        self.commit_data_model(self.sms_plan_price_model)
        self.sms_plan_discount_model = SmsPlanDiscountModel(
            **self.sms_plan_discount_test_data.existing_sms_discount_test_data
        )
        self.commit_data_model(self.sms_plan_discount_model)
        self.sms_provider_test_data = SmsProviderTestData()
        self.sms_provider_model = SmsProviderModel(
            **self.sms_provider_test_data.existing_provider
        )
        self.commit_data_model(self.sms_provider_model)
        self.sms_plan_subscription_test_data = SmsPlanSubscriptionTestData()
        self.sms_plan_subscription_model = SmsPlanSubscriptionModel(
            **self.sms_plan_subscription_test_data.existing
        )
        self.commit_data_model(self.sms_plan_subscription_model)
        self.sms_route_model = SmsRouteModel(
            **self.sms_route_test_data.existing_sms_route
        )
        self.commit_data_model(self.sms_route_model)
        self.sms_provider_report_model = SmsProviderReportModel(
            **self.sms_provider_test_data.existing_provider_report
        )
        self.commit_data_model(self.sms_provider_report_model)

    def commit_data_model(self, model):
        with get_db_session() as db_session:
            db_session.add(model)
            db_session.commit()
            db_session.refresh(model)

    def instantiate_classes(self, redis_instance):
        self.bulk_sms_repository = BulkSmsRepository()
        self.sms_repository = SmsRepository()
        self.sms_contact_repository = SmsContactRepository()
        self.sms_group_repository = SmsGroupRepository()
        self.sms_sender_id_repository = SmsSenderIdRepository()
        self.sms_template_repository = SmsTemplateRepository()
        self.sms_delivery_report_repository = SmsDeliveryReportRepository()
        self.sms_plan_repository = SmsPlanRepository()
        self.sms_plan_price_repository = SmsPlanPriceRepository()
        self.sms_plan_discount_repository = SmsPlanDiscountRepository()

        self.sms_sender_id_controller = SmsSenderIdController(
            sms_sender_id_repository=self.sms_sender_id_repository
        )
        self.sms_template_controller = SmsTemplateController(
            sms_template_repository=self.sms_template_repository,
            sms_sender_id_repository=self.sms_sender_id_repository,
        )
        self.sms_controller = SmsController(
            sms_repository=self.sms_repository,
            sms_delivery_report_repository=self.sms_delivery_report_repository,
            sms_template_controller=self.sms_template_controller,
            sms_sender_id_controller=self.sms_sender_id_controller,
            redis_service=redis_instance,
        )
        self.bulk_sms_controller = BulkSmsController(
            bulk_sms_repository=self.bulk_sms_repository,
            sms_delivery_report_repository=self.sms_delivery_report_repository,
            sms_template_controller=self.sms_template_controller,
            sms_sender_id_controller=self.sms_sender_id_controller,
            redis_service=redis_instance,
        )

        self.sms_group_controller = SmsGroupController(
            sms_group_repository=self.sms_group_repository
        )
        self.sms_contact_controller = SmsContactController(
            sms_contact_repository=self.sms_contact_repository
        )
        self.sms_plan_controller = SmsPlanController(
            sms_plan_repository=self.sms_plan_repository
        )
        self.sms_plan_price_controller = SmsPlanPriceController(
            sms_plan_price_repository=self.sms_plan_price_repository,
            sms_plan_repository=self.sms_plan_repository,
            sms_plan_discount_repository=self.sms_plan_discount_repository,
        )
        self.sms_plan_discount_controller = SmsPlanDiscountController(
            sms_plan_discount_repository=self.sms_plan_discount_repository,
            sms_plan_price_controller=self.sms_plan_price_controller,
        )
        self.sms_provider_repository = SmsProviderRepository()
        self.sms_provider_controller = SmsProviderController(
            sms_provider_repository=self.sms_provider_repository,
        )
        self.sms_plan_subscription_repository = SmsPlanSubscriptionRepository()
        self.sms_plan_subscription_controller = SmsPlanSubscriptionController(
            sms_plan_repository=self.sms_plan_repository,
            sms_plan_subscription_repository=self.sms_plan_subscription_repository,
        )
        self.sms_route_repository = SmsRouteRepository()
        self.sms_route_controller = SmsRouteController(
            sms_route_repository=self.sms_route_repository
        )
        self.sms_delivery_report_repository = SmsDeliveryReportRepository()
        self.sms_provider_report_repository = SmsProviderReportRepository()
        self.sms_delivery_report_controller = SmsDeliveryReportController(
            sms_provider_report_repository=self.sms_provider_report_repository,
            sms_delivery_report_repository=self.sms_delivery_report_repository,
        )
        self.callback_controller = CallbackController(
            sms_provider_report_repository=self.sms_provider_report_repository
        )

    def setup_patches(self, mocker, **kwargs):
        self.redis = mocker.patch(
            "app.services.redis_service.redis_conn",
            fakeredis.FakeStrictRedis(decode_responses=True),
        )
        self.jwt_decode = mocker.patch(
            "quantum_notify_auth.util.jwt.decode",
            return_value=self.mock_decode_token(str(self.bulk_sms_model.user_id)),
        )
        mocker.patch("app.core.log.MailHandler.send_mail")
        mocker.patch("app.tasks.sms_task.low_priority_sms.apply_async")
        mocker.patch("app.tasks.sms_task.medium_priority_sms.apply_async")
        mocker.patch("app.tasks.sms_task.high_priority_sms.apply_async")
