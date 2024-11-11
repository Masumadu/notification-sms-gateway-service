import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

from app import constants


class BaseConfig(BaseSettings):
    # reminder: general application settings
    app_id: str = "Quantum-Notification-Sms-Service"
    fastapi_config: str = ""
    secret_key: str = ""
    log_header: str = f"{app_id}-Log"
    cors_origins: str = "*"
    app_root: str = str(Path(__file__).parent)
    maintainer_mail_address: str = ""
    # reminder: postgres database config
    db_host: str = ""
    db_user: str = ""
    db_password: str = ""
    db_name: str = ""
    db_port: int = 5432
    db_ssl: bool = True
    # reminder: redis server config
    redis_server: str = ""
    redis_port: int = 6379
    redis_password: str = ""
    # reminder: rabbitmq server config
    rmq_server: str = ""
    rmq_port: int = 5672
    rmq_user: str = ""
    rmq_password: str = ""
    rmq_vhost: str = ""
    # reminder: jwt config
    jwt_algorithms: list = ["HS256", "RS256"]
    jwt_public_key: str = ""
    # reminder: mail server config
    mail_server: str = ""
    mail_server_port: str = ""
    default_mail_sender: str = ""
    default_mail_sender_address: str = ""
    default_mail_sender_password: str = ""
    # KEYCLOAK CONFIGURATION
    keycloak_uri: str = ""
    keycloak_realm: str = ""
    # SMS GATEWAY CONFIGURATION
    sms_eagle_base_url: str = ""
    sms_eagle_access_token: str = ""
    wire_pick_base_url: str = ""
    wire_pick_username: str = ""
    wire_pick_password: str = ""
    npontu_base_url: str = ""
    npontu_username: str = ""
    npontu_password: str = ""
    airtel_tigo_system_id: str = ""
    airtel_tigo_system_password: str = ""
    airtel_tigo_host: str = ""
    airtel_tigo_port: int = 2775
    vodafone_system_id: str = ""
    vodafone_system_password: str = ""
    vodafone_host: str = ""
    vodafone_port: int = 2775
    monthly_allowable_sms: int = 50
    sms_gw_connection_pool: int = 5
    # INTERNAL SERVICES URL
    user_service_base_url: str = ""
    user_service_ssl: bool = True
    # KAFKA CONFIGURATION
    kafka_bootstrap_servers: str = ""
    kafka_server_username: str = ""
    kafka_server_password: str = ""
    kafka_subscriptions: str = ""
    kafka_consumer_group: str = "SMS_NOTIFICATION_GROUP"
    # CELERY FLOWER CONFIGURATION
    sms_flower_port: int = 5555
    sms_flower_db_path: str = ""

    @property
    def SQLALCHEMY_DATABASE_URI(self):  # noqa
        return "postgresql+psycopg2://{db_user}:{password}@{host}:{port}/{db_name}".format(  # noqa
            db_user=self.db_user,
            host=self.db_host,
            password=self.db_password,
            port=self.db_port,
            db_name=self.db_name,
        )

    class Config:
        env_file = ".env"
        extra = "allow"


class DevelopmentConfig(BaseConfig):
    pass


class UatConfig(BaseConfig):
    pass


class ProductionConfig(BaseConfig):
    pass


class TestingConfig(BaseConfig):
    test_db_host: str = ""
    test_db_user: str = ""
    test_db_password: str = ""
    test_db_name: str = ""
    test_db_port: str = ""
    airtel_tigo_port: int = 2775
    db_ssl: bool = False

    @property
    def SQLALCHEMY_DATABASE_URI(self):  # noqa
        return "postgresql+psycopg2://{db_user}:{password}@{host}:{port}/{db_name}".format(  # noqa
            db_user=self.test_db_user,
            host=self.test_db_host,
            password=self.test_db_password,
            port=self.test_db_port,
            db_name=self.test_db_name,
        )


def get_settings():
    load_dotenv(".env")
    config_cls_dict = {
        constants.DEVELOPMENT_ENVIRONMENT: DevelopmentConfig,
        constants.UAT_ENVIRONMENT: UatConfig,
        constants.PRODUCTION_ENVIRONMENT: ProductionConfig,
        constants.TESTING_ENVIRONMENT: TestingConfig,
    }
    config_name = os.getenv("FASTAPI_CONFIG", default=constants.DEVELOPMENT_ENVIRONMENT)
    config_cls = config_cls_dict[config_name]
    return config_cls()


settings = get_settings()
