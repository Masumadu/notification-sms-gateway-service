import uuid

import pinject
from fastapi import APIRouter, Depends, Request
from fastapi_pagination import Page, Params
from quantum_notify_auth.auth import AuthorizeRequest

from app.controllers.v1 import SmsBatchController, SmsController
from app.repositories import (
    RecipientRepository,
    SenderIdRepository,
    SmsBatchRepository,
    SmsRepository,
)
from app.schema.v1 import (
    RecipientSchema,
    RecipientSmsSchema,
    SendOdooSmsSchema,
    SendSmsSchema,
    SmsBatchSchema,
    SmsQuerySchema,
    SmsResponseSchema,
    SmsSchema,
)
from app.services import RedisService

sms_router = APIRouter()
sms_base_url = "/sms/gateway/api/v1"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        SmsController,
        SmsBatchController,
        SmsRepository,
        RecipientRepository,
        SmsBatchRepository,
        SenderIdRepository,
        RedisService,
    ],
)
sms_controller: SmsController = obj_graph.provide(SmsController)


@sms_router.post(
    "/send",
    response_model=SmsResponseSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def send_sms(payload: SendSmsSchema, request: Request):
    return sms_controller.send_sms(
        auth_user=request.state.auth_user, obj_data=payload.model_dump()
    )


@sms_router.post(
    "/send/odoo",
    response_model=SmsResponseSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def send_odoo_sms(payload: SendOdooSmsSchema, request: Request):
    return sms_controller.send_odoo_sms(
        auth_user=request.state.auth_user, obj_data=payload.model_dump()
    )


@sms_router.get(
    "/messages",
    response_model=Page[SmsSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_all_sms(
    request: Request,
    query_params: SmsQuerySchema = Depends(),  # noqa
    pagination: Params = Depends(),  # noqa
):
    return sms_controller.get_all_sms(
        auth_user=request.state.auth_user,
        page_params=pagination,
        query_params=query_params.model_dump(),
    )


@sms_router.get(
    "/{sms_id}/message",
    response_model=SmsSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def get_sms(sms_id: uuid.UUID):
    return sms_controller.get_sms(obj_id=str(sms_id))


@sms_router.get(
    "/{sms_id}/batches",
    response_model=Page[SmsBatchSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_sms_batches(sms_id: uuid.UUID, pagination: Params = Depends()):  # noqa
    return sms_controller.get_sms_batches(sms_id=str(sms_id), page_params=pagination)


@sms_router.get(
    "/{sms_id}/recipients",
    response_model=Page[RecipientSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_sms_recipients(sms_id: uuid.UUID, pagination: Params = Depends()):  # noqa
    return sms_controller.get_sms_recipients(sms_id=str(sms_id), page_params=pagination)


@sms_router.get(
    "/recipient/{phone}/messages",
    response_model=Page[RecipientSmsSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_recipient_messages(
    phone: str,
    query_params: SmsQuerySchema = Depends(),  # noqa
    pagination: Params = Depends(),  # noqa
):
    return sms_controller.get_recipient_messages(
        phone=phone, page_params=pagination, query_params=query_params.model_dump()
    )
