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
            enable_auto_commit=False,
        )
    except KafkaError as exc:
        loguru_logger.error(f"KafkaError({exc}) occurred while connecting")
    else:
        subscriptions = settings.kafka_subscriptions.split("|")
        consumer.subscribe(subscriptions)
        loguru_logger.info(f"Topic Subscription List: {subscriptions}")
        loguru_logger.info("AWAITING MESSAGES\n")

        app = create_app()
        # Create Application before importing from app
        from app.controllers.v1 import SmsTaskController
        from app.repositories import SmsRepository, SmsTaskRepository

        for msg in consumer:
            data = json.loads(msg.value)
            loguru_logger.info(
                f"SmsRequest[{settings.app_name} | {settings.app_env}|{data.get('id')} | received]"  # noqa
            )
            obj_graph = pinject.new_object_graph(
                modules=None,
                classes=[
                    SmsTaskController,
                    SmsRepository,
                    SmsTaskRepository,
                ],
            )
            sms_task_controller: SmsTaskController = obj_graph.provide(SmsTaskController)
            try:
                sms_task_controller.create_sms_task(
                    sms_id=data.get("sms_id"), obj_data=data
                )
                loguru_logger.info(
                    f"SmsRequest[{settings.app_name} | {settings.app_env}|{data.get('id')} | successful]\n"  # noqa
                )
            except AppExceptionCase:
                loguru_logger.info(
                    f"SmsRequest[{settings.app_name} | {settings.app_env}|{data.get('id')} | failed]"  # noqa
                )
            consumer.commit()
            loguru_logger.info(
                f"SmsRequest[{settings.app_name} | {settings.app_env}|{data.get('id')} | offset commit successful]"  # noqa
            )
