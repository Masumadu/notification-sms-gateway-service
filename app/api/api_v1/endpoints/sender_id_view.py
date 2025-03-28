import uuid

import pinject
from fastapi import APIRouter, Depends, Request, status
from fastapi_pagination import Page, Params
from quantum_notify_auth.auth import AuthorizeRequest

from app.controllers.v1 import SenderIdController
from app.repositories import SenderIdRepository
from app.schema.v1 import AddSenderIdSchema, QuerySenderIdSchema, SenderIdSchema
from app.services import RedisService

sender_id_router = APIRouter()
sender_id_base_url = "/sms/gateway/api/v1/sender-id"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[SenderIdController, SenderIdRepository, RedisService],
)
sender_id_controller: SenderIdController = obj_graph.provide(SenderIdController)


@sender_id_router.post(
    "",
    response_model=SenderIdSchema,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(AuthorizeRequest())],
)
def add_sender_id(payload: AddSenderIdSchema, request: Request):
    return sender_id_controller.add_sender_id(
        auth_user=request.state.auth_user, obj_data=payload.model_dump()
    )


@sender_id_router.get(
    "",
    response_model=Page[SenderIdSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_all_sender_id(
    request: Request,
    query_params: QuerySenderIdSchema = Depends(),  # noqa
    pagination: Params = Depends(),  # noqa
):
    return sender_id_controller.get_all_sender_id(
        auth_user=request.state.auth_user,
        query_params=query_params.model_dump(),
        page_params=pagination,
    )


@sender_id_router.delete(
    "/{sender_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(AuthorizeRequest())],
)
def delete_sender_id(sender_id: uuid.UUID, request: Request):
    return sender_id_controller.delete_sender_id(  # noqa
        auth_user=request.state.auth_user, obj_id=str(sender_id)
    )


@sender_id_router.patch(
    "/{sender_id}/approve",
    response_model=SenderIdSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def approve_sender_id(sender_id: uuid.UUID, request: Request):
    return sender_id_controller.approve_sender_id(
        auth_user=request.state.auth_user, obj_id=str(sender_id)
    )


@sender_id_router.patch(
    "/{sender_id}/deactivate",
    response_model=SenderIdSchema,
    dependencies=[Depends(AuthorizeRequest())],
)
def deactivate_sender_id(sender_id: uuid.UUID, request: Request):
    return sender_id_controller.deactivate_sender_id(
        auth_user=request.state.auth_user, obj_id=str(sender_id)
    )