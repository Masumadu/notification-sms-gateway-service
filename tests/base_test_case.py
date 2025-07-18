import os

import pytest
from fastapi.testclient import TestClient
from quantum_notify_auth import constants

from app.controllers.v1 import SenderIdController, SmsBatchController, SmsController
from app.core.database import Base, engine, get_db_session
from app.models import (
    RecipientModel,
    RecipientRequestModel,
    SenderIdModel,
    SmsBatchModel,
    SmsModel,
)
from app.repositories import (
    RecipientRepository,
    SenderIdRepository,
    SmsBatchRepository,
    SmsRepository,
)
from tests.data import SenderIdTestData, SmsTestData
from tests.utils import MockSideEffects


@pytest.mark.usefixtures("app")
class BaseTestCase(MockSideEffects):
    @pytest.fixture
    def test_app(self, app, redis_instance, mocker):
        app_env = os.getenv("APP_ENV")
        assert app_env == constants.TESTING_ENVIRONMENT, "set APP_ENV=testing"
        self.access_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"  # noqa: E501
        self.refresh_token = self.access_token
        self.headers = {"Authorization": f"Bearer {self.access_token}"}
        Base.metadata.drop_all(bind=engine)
        redis_instance.get_client().flushdb()
        test_client = TestClient(app)
        self.setup_test_data()
        self.setup_patches(mocker)
        self.instantiate_classes(redis_instance=redis_instance)
        yield test_client
        Base.metadata.drop_all(bind=engine)
        redis_instance.get_client().flushdb()

    def setup_test_data(self):
        Base.metadata.create_all(bind=engine)
        self.sms_test_data = SmsTestData()
        self.sms_model = SmsModel(**self.sms_test_data.existing_sms)
        self.commit_data_model(self.sms_model)
        self.sms_batch_model = SmsBatchModel(**self.sms_test_data.existing_sms_task)
        self.commit_data_model(self.sms_batch_model)
        self.sms_recipient_model = RecipientModel(
            **self.sms_test_data.existing_sms_recipient
        )
        self.commit_data_model(self.sms_recipient_model)
        self.sms_recipient_request_model = RecipientRequestModel(
            **self.sms_test_data.existing_sms_recipient_request
        )
        self.commit_data_model(self.sms_recipient_request_model)
        self.sender_id_test_data = SenderIdTestData()
        self.sender_id_model = SenderIdModel(
            **self.sender_id_test_data.existing_sender_id
        )
        self.commit_data_model(self.sender_id_model)

    def commit_data_model(self, model):
        with get_db_session() as db_session:
            db_session.add(model)
            db_session.commit()
            db_session.refresh(model)

    def instantiate_classes(self, redis_instance):
        self.sms_repository = SmsRepository()
        self.sms_batch_repository = SmsBatchRepository()
        self.recipient_repository = RecipientRepository()
        self.sender_id_repository = SenderIdRepository()
        self.sender_id_controller = SenderIdController(
            sender_id_repository=self.sender_id_repository, redis_service=redis_instance
        )
        self.sms_batch_controller = SmsBatchController(
            sms_repository=self.sms_repository,
            sms_batch_repository=self.sms_batch_repository,
        )
        self.sms_controller = SmsController(
            sms_repository=self.sms_repository,
            sms_batch_repository=self.sms_batch_repository,
            recipient_repository=self.recipient_repository,
            sender_id_repository=self.sender_id_repository,
            sms_batch_controller=self.sms_batch_controller,
            redis_service=redis_instance,
        )

    def setup_patches(self, mocker, **kwargs):
        self.jwt_decode = mocker.patch(
            "quantum_notify_auth.utils.util.jwt.decode",
            return_value=self.mock_decode_token(str(self.sms_model.user_id)),
        )
        mocker.patch("quantum_notify_auth.log.MailHandler.send_mail")
        mocker.patch("app.controllers.v1.sms_controller.KafkaPublisher.publish_to_kafka")
        mocker.patch(
            "app.controllers.v1.sms_batch_controller.KafkaPublisher.publish_to_kafka"
        )
        mocker.patch("app.tasks.send_to_recovery_queue")
