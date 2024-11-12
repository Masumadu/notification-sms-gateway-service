from fastapi import FastAPI

from .endpoints import sms_base_url, sms_router


def init_api_v1(app: FastAPI):
    app.include_router(router=sms_router, tags=["Sms"], prefix=sms_base_url)
