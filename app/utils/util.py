import cProfile
import inspect
import pstats
import uuid
from datetime import datetime
from typing import List

import pytz
import requests
from fastapi import Request
from fastapi.logger import logger
from requests import Response
from smpplib import pdu

from app.core.exceptions import AppException
from app.core.log import get_error_context, get_full_class_name

utc_timezone = pytz.utc


async def rate_limit_identifier(request: Request):
    auth_user: dict = request.state.auth_user
    request_route = request.scope.get("route")
    if not auth_user:
        return f"{request.client.host}:{request_route.path}"
    return f"{auth_user.get('id')}:{request_route.path}"


def parse_status_date(date_string: str):
    naive_date_object = datetime.strptime(date_string, "%y%m%d%H%M%S")
    return naive_date_object.replace(tzinfo=utc_timezone)


def delivery_duration(ack_date, final_date):
    duration_ = (final_date - ack_date).total_seconds()
    return round(duration_, 2) if duration_ >= 0 else None


def extract_pdu_field(pdu_: pdu.PDU, field: str):
    if hasattr(pdu_, field):
        return field, str(getattr(pdu_, field) or b"", encoding="utf-8")
    return field, None


def clean_delivery_receipt(data: str):
    result = {}
    input_string = data.replace("submit date:", "submit_date:").replace(
        "done date:", "done_date:"
    )
    parts = input_string.split()
    for part in parts:
        if ":" in part:
            key, value = part.split(":", 1)
            result[key] = value
    return result


def load_in_batches(data: list, size: int):
    for _ in range(0, len(data), size):
        batch = data[_ : size + _]
        yield batch


def list_of_dict_to_set(data: List[dict]) -> set:
    return set(tuple(sorted(d.items())) for d in data)


def set_to_list_of_dict(data: set) -> list:
    return [dict(d) for d in data]


def http_request_with_exc_handler(
    url: str, method: str, raise_exc=True, **kwargs
) -> Response:
    """
    Wrapper around requests.request that handles exceptions and returns a response object.
    """
    try:
        return requests.request(method=method, url=url, **kwargs)
    except requests.exceptions.RequestException as exc:
        logger.error(f"request to {url} failed with error {exc}")
        if raise_exc:
            raise AppException.InternalServerException(
                error_message=f"request to {url} failed",
                context=get_error_context(
                    exc_class=get_full_class_name(exc),
                    module=__name__,
                    method=inspect.currentframe().f_code.co_name,
                    calling_module=inspect.stack()[1],
                    calling_method=inspect.currentframe().f_back.f_code.co_name,
                    error=f"request to {url} failed with error {exc}",
                ),
            )


def call_odoo_webhook(url: str, data: dict):
    if url and data:
        http_request_with_exc_handler(
            url=url,
            method="post",
            json={
                "id": str(uuid.uuid4()),
                "jsonrpc": "2.0",
                "params": {
                    "message_statuses": [
                        {"sms_status": key, "uuids": list(values)}
                        for key, values in data.items()
                    ],
                },
            },
            raise_exc=False,
        )


def profiler(report_name="profiler_report.prof", limit=10):
    def report(func):
        def wrapper(self, *args, **kwargs):
            with cProfile.Profile() as profile:
                result = func(self, *args, **kwargs)
            # reminder: save profiling results to a file
            profile.dump_stats(report_name)
            # reminder: print profiling statistics to console
            stats = pstats.Stats(report_name)
            stats.strip_dirs()
            stats.sort_stats("cumulative")
            stats.print_stats(limit)
            return result

        return wrapper

    return report
