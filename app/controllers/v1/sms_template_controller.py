import re
from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from jinja2 import Environment as Jinja2Environment
from jinja2.exceptions import TemplateError

from app.core.exceptions import AppException
from app.models import SmsTemplateModel
from app.repositories import SmsSenderIdRepository, SmsTemplateRepository
from app.utils import remove_none_fields


class SmsTemplateController:
    def __init__(
        self,
        sms_template_repository: SmsTemplateRepository,
        sms_sender_id_repository: SmsSenderIdRepository,
    ):
        self.sms_template_repository = sms_template_repository
        self.sms_sender_id_repository = sms_sender_id_repository
        self.jinja2_environment = Jinja2Environment()

    def create_template(self, auth_user: dict, obj_data: dict) -> SmsTemplateModel:
        sender: str = obj_data.get("sender")
        if sender:
            obj_data["sender_id"] = self.sms_sender_id_repository.find(
                filter_param={"user_id": auth_user.get("id"), "sender": sender}
            ).id
        user_id = auth_user.get("id")
        return self.sms_template_repository.create(
            obj_in={
                "user_id": user_id,
                "sender_id": obj_data.get("sender_id"),
                "placeholders": obj_data.get("placeholders"),
                "content": obj_data.get("content"),
                "name": obj_data.get("name"),
                "tags": obj_data.get("tags"),
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    def get_all_templates(
        self, auth_user: dict, page_params: Params, query_params: dict
    ) -> paginate:
        return self.sms_template_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            filter_params=remove_none_fields({"user_id": auth_user.get("id")}),
            paginate_data=True,
            page_params=page_params,
        )

    def get_template(self, auth_user: dict, obj_id: str) -> SmsTemplateModel:
        return self.sms_template_repository.find_by_id(obj_id=obj_id)

    def update_template(self, auth_user: dict, obj_data: dict) -> SmsTemplateModel:
        return self.sms_template_repository.update_by_id(
            obj_id=obj_data.get("template_id"), obj_in=remove_none_fields(obj_data)
        )

    def delete_template(self, auth_user: dict, obj_id: str) -> None:
        self.sms_template_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "is_deleted": True,
                "deleted_by": auth_user.get("id"),
                "deleted_at": datetime.utcnow(),
            },
        )
        return None

    def generate_message(self, query_template: dict, keywords: dict):
        try:
            keywords = keywords or {}
            sms_template: SmsTemplateModel = self.sms_template_repository.find(
                filter_param=remove_none_fields(query_template)
            )
            jinja2_template = self.jinja2_environment.from_string(sms_template.content)
            message = jinja2_template.render(**keywords)
            # reminder: get placeholders from template
            for placeholder in sms_template.placeholders:
                if placeholder.get("is_sensitive"):
                    item = placeholder.get("key")
                    keywords[item] = re.sub(".", "*", str(keywords.get(item)))
            redacted_message = jinja2_template.render(**keywords)
            return {
                "message": message,
                "redacted_message": redacted_message,
                "sender_id": sms_template.sender_id,
                "tags": sms_template.tags,
            }
        except TemplateError as exc:
            raise AppException.BadRequestException(error_message=f"TemplateError({exc})")
