import cProfile
import inspect
import json
import pstats
from typing import Union

import pytz
import requests
from fastapi import status
from fastapi.logger import logger
from requests import Response

from app.core.exceptions import AppException
from app.core.log import get_error_context, get_full_class_name

utc_timezone = pytz.utc


def load_in_batches(data: list, size: int):
    for _ in range(0, len(data), size):
        batch = data[_ : size + _]
        yield batch


def http_request_with_exc_handler(
    url: str, method: str, raise_exc=True, status_code=status.HTTP_200_OK, **kwargs
) -> Union[Response, None]:
    """
    Wrapper around requests.request that handles exceptions and returns a response object.
    """
    try:
        response = requests.request(method=method, url=url, **kwargs)
        if response.status_code != status_code:
            raise AppException.BadRequestException(error_message=response.json())
        return response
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
        return None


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


def to_dict(data: str):
    if isinstance(data, str):
        return json.loads(data)
    return data
