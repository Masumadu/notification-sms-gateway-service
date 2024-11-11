import uuid

import pinject
from fastapi import APIRouter, Depends, Request
from fastapi_pagination import Page, Params
from quantum_notify_auth import AuthorizeRequest

from app.controllers.v1 import (
    BulkSmsController,
    SmsSenderIdController,
    SmsTemplateController,
)
from app.repositories import (
    SmsRepository,
    RecipientRepository,
    SmsRecipientRepository,
)
from app.schema.v1 import (
    BulkSmsQuerySchema,
    BulkSmsSchema,
    BulkSMSWithTemplateSchema,
    SendBulkSmsOdooSchema,
    SendBulkSmsSchema,
    SMSResponseSchema,
)
from app.services import RedisService

bulk_sms_router = APIRouter()
bulk_sms_base_url = "/sms/api/v1/send"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        BulkSmsController,
        SmsRepository,
        RecipientRepository,
        SmsRecipientRepository,
        RedisService,
    ],
)
bulk_sms_controller: BulkSmsController = obj_graph.provide(BulkSmsController)


@bulk_sms_router.post(
    "",
    response_model=SMSResponseSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def send_sms(payload: SendBulkSmsSchema, request: Request):
    return bulk_sms_controller.send_bulk_sms(
        auth_user=request.state.auth_user, obj_data=payload.model_dump()
    )


@bulk_sms_router.get(
    "",
    response_model=Page[BulkSmsSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_all_bulk_sms(
    request: Request,
    query_params: BulkSmsQuerySchema = Depends(),  # noqa
    pagination: Params = Depends(),  # noqa
):
    return bulk_sms_controller.get_all_bulk_sms(
        auth_user=request.state.auth_user,
        page_params=pagination,
        query_params=query_params.model_dump(),
    )


@bulk_sms_router.get(
    "/{msg_id}",
    response_model=BulkSmsSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def get_bulk_sms(msg_id: uuid.UUID):
    return bulk_sms_controller.get_bulk_sms(obj_id=str(msg_id))


@bulk_sms_router.post(
    "/template",
    response_model=SMSResponseSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def send_bulk_sms_with_template(payload: BulkSMSWithTemplateSchema, request: Request):
    return bulk_sms_controller.send_bulk_sms_with_template(
        auth_user=request.state.auth_user, obj_data=payload.model_dump()
    )


@bulk_sms_router.post(
    "/odoo",
    response_model=SMSResponseSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def send_bulk_sms_with_odoo(payload: SendBulkSmsOdooSchema, request: Request):
    return bulk_sms_controller.send_bulk_sms_to_odoo_recipients(
        auth_user=request.state.auth_user, obj_data=payload.model_dump()
    )
