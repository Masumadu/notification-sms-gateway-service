import json
import os
import sys

import pinject
from kafka import KafkaConsumer
from kafka.errors import KafkaError
from loguru import logger as loguru_logger

# Add "app" root to PYTHONPATH so we can import from app i.e. from app import create_app.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from quantum_notify_auth.exceptions import AppExceptionCase  # noqa: E402

from app import create_app  # noqa: E402
from config import settings  # noqa: E402

if __name__ == "__main__":
    loguru_logger.info("CONNECTING TO KAFKA SERVER")
    try:
        consumer = KafkaConsumer(
            bootstrap_servers=settings.kafka_bootstrap_servers.split("|"),
            auto_offset_reset="earliest",
            group_id=settings.kafka_subscription,
            security_protocol=settings.kafka_security_protocol,
            sasl_mechanism=settings.kafka_sasl_mechanism,
            sasl_plain_username=settings.kafka_server_username,
            sasl_plain_password=settings.kafka_server_password,
            enable_auto_commit=False,
        )
    except KafkaError as exc:
        loguru_logger.error(f"KafkaError({exc}) occurred while connecting")
    else:
        subscription = settings.kafka_subscription.split("|")
        consumer.subscribe(subscription)
        loguru_logger.info(f"Topic Subscription List: {subscription}")
        loguru_logger.info("AWAITING MESSAGES\n")

        app = create_app()
        # Create Application before importing from app
        from app.controllers.v1 import SmsBatchController
        from app.repositories import SmsBatchRepository, SmsRepository

        for msg in consumer:
            message = json.loads(msg.value)
            data = message.get("data")
            sms_id = data.get("sms_id")
            total = len(data.get("recipients"))
            loguru_logger.info(
                f"SmsRequest[{settings.app_name}({settings.app_env}) | Sms{sms_id, total} | Received]"  # noqa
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
                sms_batch_controller.create_sms_batch(obj_data=data)
                loguru_logger.info(
                    f"SmsRequest[{settings.app_name}({settings.app_env}) | Sms{sms_id, total} | Successful]\n"  # noqa
                )
            except AppExceptionCase:
                loguru_logger.error(
                    f"SmsRequest[{settings.app_name}({settings.app_env}) | Sms{sms_id, total} | Failed]"  # noqa
                )
            consumer.commit()
            loguru_logger.info(
                f"SmsRequest[{settings.app_name}({settings.app_env}) | Sms{sms_id, total} | Offset_Commit_Successful]"  # noqa
            )
