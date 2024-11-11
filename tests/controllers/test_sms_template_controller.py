import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import SmsTemplateModel
from tests.base_test_case import BaseTestCase


class TestSmsTemplateController(BaseTestCase):
    @pytest.mark.controller
    def test_create_template(self, test_app):
        result = self.sms_template_controller.create_template(
            auth_user=self.mock_decode_token(self.sms_template_model.user_id),
            obj_data=self.sms_template_test_data.create_sms_with_template_test_data,
        )
        assert result
        assert isinstance(result, SmsTemplateModel)

    @pytest.mark.controller
    def test_create_template_not_found_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            data = self.sms_template_test_data.create_sms_with_template_test_data.copy()
            data["sender"] = "invalid"
            self.sms_template_controller.create_template(
                auth_user=self.mock_decode_token(self.sms_template_model.user_id),
                obj_data=data,
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_get_all_templates(self, test_app):
        result = self.sms_template_controller.get_all_templates(
            page_params=Params(),
            query_params={},
            auth_user=self.mock_decode_token(self.sms_template_model.user_id),
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_template(self, test_app):
        result = self.sms_template_controller.get_template(
            auth_user=self.mock_decode_token(self.sms_template_model.user_id),
            obj_id=self.sms_template_model.id,
        )
        assert result
        assert isinstance(result, SmsTemplateModel)

    @pytest.mark.controller
    def test_get_template_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_template_controller.get_template(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_update_template(self, test_app):
        result = self.sms_template_controller.update_template(
            auth_user=self.mock_decode_token(self.sms_model.user_id),
            obj_data={
                "template_id": self.sms_template_model.id,
                "placeholders": [
                    {
                        "key": "l400160647y3821u3262s9205WP8a",
                        "description": "string",
                        "is_sensitive": False,
                    }
                ],
                "content": "string",
                "sender_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            },
        )
        assert result
        assert isinstance(result, SmsTemplateModel)

    @pytest.mark.controller
    def test_update_template_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_template_controller.update_template(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data={
                    "template_id": str(uuid.uuid4()),
                    "placeholders": [
                        {
                            "key": "l400160647y3821u3262s9205WP8aTI277",
                            "description": "string",
                            "is_sensitive": False,
                        }
                    ],
                    "content": "string",
                    "sender_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                },
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_delete_template(self, test_app):
        result = self.sms_template_controller.delete_template(
            auth_user=self.mock_decode_token(self.sms_template_model.user_id),
            obj_id=self.sms_template_model.id,
        )
        assert result is None

    @pytest.mark.controller
    def test_delete_template_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_template_controller.delete_template(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_generate_message(self, test_app):
        result = self.sms_template_controller.generate_message(
            keywords=self.bulk_sms_test_data.send_bulk_sms_with_template.get("keywords"),
            query_template={"id": self.sms_template_model.id},
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_generate_message_template_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.sms_template_controller.generate_message(
                keywords=self.bulk_sms_test_data.send_bulk_sms_with_template.get(
                    "keywords"
                ),
                query_template={"id": uuid.uuid4()},
            )
        assert not_found.value.status_code == 404
