from decimal import Decimal
from io import BytesIO

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from openpyxl import Workbook
from quantum_notify_auth.util import AccountRoleEnum

from app.repositories import SmsDeliveryReportRepository, SmsProviderReportRepository
from app.utils import remove_none_fields


class SmsDeliveryReportController:
    def __init__(
        self,
        sms_delivery_report_repository: SmsDeliveryReportRepository,
        sms_provider_report_repository: SmsProviderReportRepository,
    ):
        self.sms_delivery_report_repository = sms_delivery_report_repository
        self.sms_provider_report_repository = sms_provider_report_repository

    def get_all_delivery_report(
        self, auth_user: dict, page_params: Params, query_params: dict
    ) -> paginate:
        return self.sms_delivery_report_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            date_filter={
                "date": query_params.get("date"),
                "min_date": query_params.get("min_date"),
                "max_date": query_params.get("max_date"),
                "column": query_params.get("date_column"),
            },
            filter_params=remove_none_fields(
                {
                    "status": query_params.get("status"),
                    "created_by": self.user_specific(auth_user),
                }
            ),
            paginate_data=True,
            page_params=page_params,
        )

    def get_provider_report(
        self, auth_user: dict, page_params: Params, query_params: dict
    ) -> paginate:
        return self.sms_provider_report_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            date_filter={
                "date": query_params.get("date"),
                "min_date": query_params.get("min_date"),
                "max_date": query_params.get("max_date"),
                "column": query_params.get("date_column"),
            },
            filter_params=remove_none_fields(
                {
                    "recipient_network": query_params.get("recipient_network"),
                    "message_status": query_params.get("status"),
                    "is_final_status": query_params.get("is_final_status"),
                    "created_by": self.user_specific(auth_user),
                }
            ),
            paginate_data=True,
            page_params=page_params,
        )

    def get_all_provider_report(self, auth_user: dict, query_params: dict):
        return self.sms_provider_report_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            date_filter={
                "date": query_params.get("date"),
                "min_date": query_params.get("min_date"),
                "max_date": query_params.get("max_date"),
                "column": query_params.get("date_column"),
            },
            filter_params=remove_none_fields(
                {
                    "recipient_network": query_params.get("recipient_network"),
                    "message_status": query_params.get("status"),
                    "is_final_status": query_params.get("is_final_status"),
                    "created_by": self.user_specific(auth_user),
                }
            ),
        )

    def download_provider_report(self, auth_user: dict, query_params: dict):
        page_param = Params()
        page_param.size = 100
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "SMS Report"
        sheet.append(
            [
                "phone",
                "route",
                "delivery_status",
                "received_date",
                "dispatched_date",
                "sent_date",
                "dlv_blw_10_sec",
                "dlv_abv_10_sec",
                "dlv_eq_120_sec",
                "dlv_grt_120_sec",
            ]
        )
        while True:
            result = self.get_provider_report(
                auth_user=auth_user, query_params=query_params, page_params=page_param
            )
            if page_param.page > result.pages:
                break
            sheet = self.write_to_sheet(sheet, result.items)
            page_param.page += 1
        return self.stream_report(workbook)

    # noinspection PyMethodMayBeStatic
    def write_to_sheet(self, sheet, records: list):
        for record in records:
            data = {
                "phone": record.recipient,
                "route": record.name,
                "delivery_status": record.message_status,
                "received_date": str(record.created_at),
                "dispatched_date": str(record.acknowledged_date),
                "sent_date": str(record.message_status_date),
                "dlv_blw_10_sec": self.delivery_duration(record, max_=Decimal(10)),
                "dlv_abv_10_sec": self.delivery_duration(
                    record, min_=Decimal(10.1), max_=Decimal(119.9)
                ),
                "dlv_eq_120_sec": self.delivery_duration(
                    record, min_=Decimal(120), max_=Decimal(120)
                ),
                "dlv_grt_120_sec": self.delivery_duration(
                    record, min_=Decimal(120.1), max_=Decimal(240)
                ),
            }
            sheet.append(list(data.values()))
        return sheet

    # noinspection PyMethodMayBeStatic
    def delivery_duration(self, record, max_: Decimal, min_: Decimal = 0):
        if record.delivery_duration_sec is not None:
            if min_ <= Decimal(record.delivery_duration_sec) <= max_:
                return record.delivery_duration_sec
        return None

    # noinspection PyMethodMayBeStatic
    def stream_report(self, workbook):
        file_stream = BytesIO()
        workbook.save(file_stream)
        file_stream.seek(0)
        return file_stream

    # noinspection PyMethodMayBeStatic
    def user_specific(self, auth_user: dict):
        if (
            auth_user.get("account_role", {}).get("role", {}).get("name")
            == AccountRoleEnum.super_admin.value
        ):
            access = None
        else:
            access = auth_user.get("id")
        return access
