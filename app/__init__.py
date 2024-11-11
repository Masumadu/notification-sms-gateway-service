from logging.config import dictConfig
from pathlib import Path

import redis.asyncio as redis
from fastapi import Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi_limiter import FastAPILimiter
from fastapi_pagination import add_pagination
from quantum_notify_auth import QuantumNotifyAuth, jwt_apikey_auth
from sqlalchemy.exc import DBAPIError

from app import api
from app.core.database import get_db_session
from app.core.exceptions import AppException, AppExceptionCase, app_exception_handler
from app.core.extensions import celery
from app.core.log import log_config
from app.services import RedisService
from app.utils import rate_limit_identifier
from config import settings

APP_ROOT = Path(__file__).parent.parent


def create_app(**kwargs):
    dictConfig(log_config())
    app = FastAPI(
        title="Quantum Notification Sms Service",
        description="service for sending sms",
        version="0.0.1",
        docs_url="/sms/",
        openapi_url="/sms/openapi.json",
        dependencies=[Depends(jwt_apikey_auth)],
    )
    register_api_routers(app)
    register_middlewares(app)
    register_extensions(app)
    configure_rate_limiter(app, rate_limit_backend=kwargs.get("rate_limit_backend"))
    return app


def register_api_routers(app: FastAPI):
    api.init_api_v1(app)

    @app.get("/", include_in_schema=False)
    def index():
        return RedirectResponse("/sms/")

    return None


def register_middlewares(app: FastAPI):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins.split("|"),
        allow_methods=["*"],
        allow_headers=["*"],
    )
    return None


def register_extensions(app: FastAPI):
    add_pagination(app)
    QuantumNotifyAuth.init(app, settings, RedisService)

    @app.exception_handler(HTTPException)
    def handle_http_exception(request, exc):
        return app_exception_handler.http_exception_handler(exc)

    @app.exception_handler(DBAPIError)
    def handle_db_exception(request, exc):
        return app_exception_handler.db_exception_handler(exc)

    @app.exception_handler(AppExceptionCase)
    def handle_app_exceptions(request, exc):
        return app_exception_handler.app_exception_handler(exc)

    @app.exception_handler(RequestValidationError)
    def handle_validation_exceptions(request, exc):
        return app_exception_handler.validation_exception_handler(exc)

    return None


def init_celery():
    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery


def configure_rate_limiter(app, rate_limit_backend=None):
    rate_limit_backend = (
        redis.from_url(
            f"redis://:{settings.redis_password}@{settings.redis_server}:{settings.redis_port}",
            encoding="utf-8",
            decode_responses=True,
        )
        if not rate_limit_backend
        else rate_limit_backend
    )

    @app.on_event("startup")
    async def startup():
        await FastAPILimiter.init(
            redis=rate_limit_backend, identifier=rate_limit_identifier
        )

    return None
