import json
import os
import sys

import pinject
from kafka import KafkaConsumer
from kafka.errors import KafkaError
from loguru import logger as loguru_logger

# Add "app" root to PYTHONPATH so we can import from app i.e. from app import create_app.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app  # noqa: E402
from app.constants import SMS_REQUEST_TOPIC  # noqa: E402
from app.core.exceptions import AppExceptionCase  # noqa: E402
from config import settings  # noqa: E402

MESSAGE_ID = SMS_REQUEST_TOPIC.format(settings.kafka_subscription).upper()

if __name__ == "__main__":
    loguru_logger.info("CONNECTING TO KAFKA SERVER")
    try:
        consumer = KafkaConsumer(
            bootstrap_servers=settings.kafka_bootstrap_servers.split("|"),
            auto_offset_reset="earliest",
            group_id=MESSAGE_ID,
            security_protocol=settings.kafka_security_protocol,
            sasl_mechanism=settings.kafka_sasl_mechanism,
            sasl_plain_username=settings.kafka_server_username,
            sasl_plain_password=settings.kafka_server_password,
            enable_auto_commit=False,
        )
    except KafkaError as exc:
        loguru_logger.error(f"KafkaError({exc}) occurred while connecting")
    else:
        subscription = MESSAGE_ID.split("|")
        consumer.subscribe(subscription)
        loguru_logger.info(f"Topic Subscription List: {subscription}")
        loguru_logger.info("AWAITING MESSAGES\n")

        app = create_app()
        # Create Application before importing from app
        from app.controllers.v1 import SmsBatchController
        from app.repositories import SmsBatchRepository, SmsRepository

        for msg in consumer:
            message = json.loads(msg.value)
            data, metadata = message.get("data"), message.get("metadata")
            sms_id = data.get("sms_id")
            total = len(data.get("recipients"))
            loguru_logger.info(
                f"SmsRequest[{settings.app_name}({settings.app_env}) | Sms{sms_id, total} | received]"  # noqa
            )
            obj_graph = pinject.new_object_graph(
                modules=None,
                classes=[
                    SmsBatchController,
                    SmsRepository,
                    SmsBatchRepository,
                ],
            )
            sms_batch_controller: SmsBatchController = obj_graph.provide(
                SmsBatchController
            )
            try:
                sms_batch_controller.create_sms_batch(obj_data=data, metadata=metadata)
                loguru_logger.info(
                    f"SmsRequest[{settings.app_name}({settings.app_env}) | Sms{sms_id, total} | successful]\n"  # noqa
                )
            except AppExceptionCase:
                loguru_logger.info(
                    f"SmsRequest[{settings.app_name}({settings.app_env}) | Sms{sms_id, total} | failed]"  # noqa
                )
            consumer.commit()
            loguru_logger.info(
                f"SmsRequest[{settings.app_name}({settings.app_env}) | Sms{sms_id, total} | offset commit successful]"  # noqa
            )
