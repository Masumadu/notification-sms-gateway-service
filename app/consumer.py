import json
import os
import sys
import uuid

import pinject
from kafka import KafkaConsumer
from kafka.errors import KafkaError
from loguru import logger as loguru_logger

# Add "app" root to PYTHONPATH so we can import from app i.e. from app import create_app.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app  # noqa: E402
from app.core.exceptions import AppExceptionCase  # noqa: E402
from config import settings  # noqa: E402

if __name__ == "__main__":
    loguru_logger.info("CONNECTING TO KAFKA SERVER")
    try:
        consumer = KafkaConsumer(
            bootstrap_servers=settings.kafka_bootstrap_servers.split("|"),
            auto_offset_reset="earliest",
            group_id=settings.kafka_consumer_group,
            security_protocol="SASL_PLAINTEXT",
            sasl_mechanism="SCRAM-SHA-256",
            sasl_plain_username=settings.kafka_server_username,
            sasl_plain_password=settings.kafka_server_password,
            # session_timeout_ms=60000,
            enable_auto_commit=False,
        )
    except KafkaError as exc:
        loguru_logger.error(f"KafkaError({exc}) occurred while connecting")
    else:
        consumer.subscribe(settings.kafka_subscriptions)
        loguru_logger.info(
            f"Event Subscription List: {settings.kafka_subscriptions.split('|')}"
        )
        loguru_logger.info("AWAITING MESSAGES\n")

        app = create_app()
        # Create Application before importing from app
        from app.controllers.v1 import (
            BulkSmsController,
            SmsSenderIdController,
            SmsTemplateController,
        )
        from app.repositories import (
            BulkSmsRepository,
            SmsDeliveryReportRepository,
            SmsSenderIdRepository,
            SmsTemplateRepository,
        )

        for msg in consumer:
            data = json.loads(msg.value)
            message_id = str(uuid.uuid4())
            loguru_logger.info(
                f"Message [{settings.default_mail_sender} | {message_id} | {msg} | received]"  # noqa
            )
            obj_graph = pinject.new_object_graph(
                modules=None,
                classes=[
                    BulkSmsController,
                    BulkSmsRepository,
                    SmsSenderIdController,
                    SmsDeliveryReportRepository,
                    SmsTemplateController,
                    SmsTemplateRepository,
                    SmsSenderIdRepository,
                ],
            )
            bulk_sms_controller: BulkSmsController = obj_graph.provide(BulkSmsController)
            try:
                bulk_sms_controller.send_bulk_sms(
                    auth_user={"id": data.get("user_id")},
                    obj_data={
                        "id": data.get("id"),
                        "recipients": data.get("recipients"),
                        "sender": data.get("sender"),
                        "message": data.get("message"),
                    },
                )
                loguru_logger.success(
                    f"Message [{settings.default_mail_sender} | {message_id} | successful]\n"  # noqa
                )
            except AppExceptionCase as exc:
                loguru_logger.error(
                    f"Message [{settings.default_mail_sender} | {message_id} | {exc} | failed]\n"  # noqa
                )
            consumer.commit()
            loguru_logger.success(
                f"Message [{settings.default_mail_sender} | {message_id} | offset commit successful]\n"  # noqa
            )
