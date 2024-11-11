# import inspect
#
# import requests
# from pybreaker import CircuitBreaker
# from requests import exceptions as request_exception
# from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential
#
# from app.core.exceptions import AppException
# from app.core.log import get_error_context, get_full_class_name
#
#
# class ServiceRequest:
#     """
#     This class handles request to other microservice. Request to service are implemented
#     with retry and circuit breaker pattern.
#     """
#
#     def __init__(self, fail_max=1, reset_timeout=15):
#         self.circuit_breaker = CircuitBreaker(
#             fail_max=fail_max, reset_timeout=reset_timeout
#         )
#
#     @retry(
#         retry=retry_if_exception_type(AppException.InternalServerException),
#         wait=wait_exponential(),
#         stop=stop_after_attempt(2),
#     )
#     def data_request(self, method: str, url: str, params: dict, headers: dict):
#         try:
#             response = requests.request(
#                 method=method, url=url, headers=headers, params=params, timeout=5
#             )
#         except request_exception.RequestException as exc:
#             raise AppException.InternalServerException(
#                 error_message=f"request to {url} failed with error {exc}",
#                 context=get_error_context(
#                     exc_class=get_full_class_name(exc),
#                     module=__name__,
#                     method=inspect.currentframe().f_code.co_name,
#                     calling_module=inspect.stack()[1],
#                     calling_method=inspect.currentframe().f_back.f_code.co_name,
#                     error=f"Request to {url} encountered an error {exc}",
#                 ),
#             )
#         return response
#
#     def breaker_api_call(self, method, url, headers, params=None):
#         return self.circuit_breaker.call(
#             self.data_request, method=method, url=url, params=params, headers=headers
#         )
#
#     # noinspection PyMethodMayBeStatic
#     def validate_response(
#         self, response: object, response_properties: list, response_schema
#     ):
#         if not isinstance(response, response_schema.type):
#             raise AppException.ValidationException(error_message="invalid response type")
#         all_properties_exist = all(
#             key in response_properties for key in response_schema.properties
#         )
#         if not all_properties_exist:
#             raise AppException.ValidationException(
#                 error_message="invalid response properties"
#             )
#         return response
