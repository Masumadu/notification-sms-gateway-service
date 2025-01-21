from fastapi import FastAPI

from .endpoints import (
    message_type_base_url,
    message_type_router,
    sender_id_base_url,
    sender_id_router,
    sms_base_url,
    sms_router,
)


def init_api_v1(app: FastAPI):
    app.include_router(router=sms_router, tags=["Sms"], prefix=sms_base_url)
    app.include_router(
        router=message_type_router,
        tags=["Sms Message Type"],
        prefix=message_type_base_url,
        include_in_schema=False,
    )
    app.include_router(
        router=sender_id_router, tags=["Sms Sender Id"], prefix=sender_id_base_url
    )
