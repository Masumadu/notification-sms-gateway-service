import uuid

import pinject
from fastapi import APIRouter, Depends, Request
from fastapi_pagination import Page, Params
from quantum_notify_auth import AuthorizeRequest

from app.controllers.v1 import (
    SmsController,
    SmsSenderIdController,
    SmsTemplateController,
)
from app.repositories import (
    SmsDeliveryReportRepository,
    SmsRepository,
    SmsSenderIdRepository,
    SmsTemplateRepository,
)
from app.schema.v1 import (
    SendSingleSmsSchema,
    SingleSmsQuerySchema,
    SingleSmsSchema,
    SingleSMSTemplateSchema,
    SMSResponseSchema,
)
from app.services import RedisService

sms_router = APIRouter()
sms_base_url = "/sms/api/v1/send"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        SmsController,
        SmsRepository,
        SmsDeliveryReportRepository,
        SmsTemplateController,
        SmsTemplateRepository,
        SmsSenderIdController,
        SmsSenderIdRepository,
        RedisService,
    ],
)
sms_controller: SmsController = obj_graph.provide(SmsController)


@sms_router.post(
    "",
    response_model=SMSResponseSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def send_sms(payload: SendSingleSmsSchema, request: Request) -> dict:
    return sms_controller.send_sms(
        auth_user=request.state.auth_user, obj_data=payload.model_dump()
    )


@sms_router.get(
    "",
    response_model=Page[SingleSmsSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_all_single_sms(
    request: Request,
    query_params: SingleSmsQuerySchema = Depends(),  # noqa
    pagination: Params = Depends(),  # noqa
):
    return sms_controller.get_all_sms(
        auth_user=request.state.auth_user,
        page_params=pagination,
        query_params=query_params.model_dump(),
    )


@sms_router.get(
    "/{msg_id}",
    response_model=SingleSmsSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def get_single_sms(msg_id: uuid.UUID):
    return sms_controller.get_sms(obj_id=str(msg_id))


@sms_router.post(
    "/template",
    response_model=SMSResponseSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def send_sms_with_template(payload: SingleSMSTemplateSchema, request: Request):
    return sms_controller.send_sms_with_template(
        auth_user=request.state.auth_user, obj_data=payload.model_dump()
    )
