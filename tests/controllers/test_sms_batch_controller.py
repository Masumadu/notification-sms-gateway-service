from unittest import mock

import pytest

from app.producer import KafkaPublisher
from tests.base_test_case import BaseTestCase


class TestSmsBatchController(BaseTestCase):
    @pytest.mark.controller
    def test_create_sms_batch(self, test_app):
        result = self.sms_batch_controller.create_sms_batch(
            obj_data=self.sms_test_data.sms_batch
        )
        assert result is None

    @pytest.mark.controller
    def test_create_odoo_sms_batch(self, test_app):
        result = self.sms_batch_controller.create_sms_batch(
            obj_data=self.sms_test_data.odoo_sms_batch
        )
        assert result is None

    @pytest.mark.controller
    def test_kafka_exception(self, test_app):
        with mock.patch.object(KafkaPublisher, "publish_to_kafka") as kafka_mock:
            kafka_mock.side_effect = self.mock_kafka_exception
            result = self.sms_batch_controller.create_sms_batch(
                obj_data=self.sms_test_data.sms_batch
            )
        assert result is None
