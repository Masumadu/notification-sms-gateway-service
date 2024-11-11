import os

from app import constants, create_app

config_env = os.getenv("FASTAPI_CONFIG")
assert (
    config_env != constants.TESTING_ENVIRONMENT
), "set FASTAPI_CONFIG=development|uat|production"
app = create_app()
