from fastapi import FastAPI

from .endpoints import sender_id_base_url, sender_id_router, sms_base_url, sms_router


def init_api_v1(app: FastAPI):
    app.include_router(router=sms_router, tags=["Sms"], prefix=sms_base_url)
    app.include_router(
        router=sender_id_router, tags=["Sms Sender Id"], prefix=sender_id_base_url
    )
