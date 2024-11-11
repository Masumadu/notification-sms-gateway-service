from datetime import datetime

from fastapi_pagination.ext.sqlalchemy import paginate

from app.constants import SmsProviderEnum, SmsRouteEnum
from app.repositories import SmsRouteRepository
from app.utils import remove_none_fields


class SmsRouteController:
    def __init__(self, sms_route_repository: SmsRouteRepository):
        self.sms_route_repository = sms_route_repository

    def add_route(self, auth_user: dict, obj_data: dict) -> dict:
        return self.sms_route_repository.create(
            obj_in={
                **obj_data,
                "created_by": auth_user.get("id"),
                "updated_by": auth_user.get("id"),
            }
        )

    def get_all_routes(self, query_params: dict) -> paginate:
        return self.sms_route_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            filter_params=remove_none_fields(
                {"is_active": query_params.get("is_active")}
            ),
        )

    def update_route(self, route_id: str, obj_data: dict) -> paginate:
        return self.sms_route_repository.update_by_id(
            obj_id=route_id, obj_in=remove_none_fields(obj_data)
        )

    def delete_route(self, auth_user: dict, route_id: str):
        self.sms_route_repository.update_by_id(
            obj_id=route_id,
            obj_in={
                "is_deleted": True,
                "is_active": False,
                "deleted_at": datetime.utcnow(),
                "deleted_by": auth_user.get("id"),
            },
        )
        return None

    def reset_route(self, recipient: str, message_type: str, obj_data: dict) -> paginate:
        new_routes = obj_data.get("routes")
        for route in new_routes:
            old_route = self.sms_route_repository.find_by_id(route.get("id"))
            duplicate_route = self.sms_route_repository.find(
                filter_param={
                    "recipient": recipient,
                    "message_type": message_type,
                    "priority": route.get("priority"),
                }
            )
            self.exchange_priority(old_route, duplicate_route)
        return self.sms_route_repository.find_all(
            filter_param={"recipient": recipient, "message_type": message_type}
        )

    def exchange_priority(self, old_route, duplicate_route):
        self.sms_route_repository.update_by_id(
            obj_id=duplicate_route.id, obj_in={"priority": 0}
        )
        self.sms_route_repository.update_by_id(
            obj_id=old_route.id, obj_in={"priority": duplicate_route.priority}
        )
        self.sms_route_repository.update_by_id(
            obj_id=duplicate_route.id, obj_in={"priority": old_route.priority}
        )
        return None

    # noinspection PyMethodMayBeStatic
    def route_gateway(self):
        return {
            "recipient_network": [recipient.value for recipient in SmsProviderEnum],
            "sms_gateway": [route.value for route in SmsRouteEnum],
        }
