# import json
# from typing import List, Union
#
# import jwt
# from fastapi import Depends, Request
# from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
# from fastapi.security.api_key import APIKeyHeader
# from jwt.exceptions import PyJWTError
# from pybreaker import CircuitBreakerError
#
# from app.core.exceptions import AppException
# from app.enums import AccountRoleEnum
# from config import settings
#
# from .api_key import encrypt_string
# from .external_service import USER_ACCOUNT_PROPERTIES
#
#
# class KeycloakJwtAuthentication(HTTPBearer):
#     def __init__(self, auto_error: bool = False):
#         super().__init__(auto_error=auto_error)
#
#     async def __call__(self, request: Request):
#         credentials: HTTPAuthorizationCredentials = await super().__call__(request)
#         if credentials:
#             if not credentials.scheme == "Bearer":
#                 raise AppException.UnauthorizedException(
#                     error_message="invalid authentication scheme"
#                 )
#             payload = self.decode_token(token=credentials.credentials)
#             request.state.jwt_payload = payload
#             return payload
#         return None
#
#     # noinspection PyMethodMayBeStatic
#     def decode_token(self, token: str):
#         public_key = f"-----BEGIN PUBLIC KEY-----\n{''.join(settings.jwt_public_key.split())}\n-----END PUBLIC KEY-----"  # noqa
#         try:
#             payload: dict = jwt.decode(
#                 jwt=token,
#                 key=public_key,
#                 algorithms=settings.jwt_algorithms,
#                 audience="account",
#                 issuer=f"{settings.keycloak_uri}/realms/{settings.keycloak_realm}",
#             )
#             return payload
#         except PyJWTError as exc:
#             raise AppException.BadRequestException(error_message=exc.args)
#
#
# class ApiKeyAuthentication(APIKeyHeader):
#     def __init__(self, auto_error: bool = False):
#         super().__init__(name="X-Api-Key", auto_error=auto_error)
#
#     async def __call__(self, request: Request):
#         apikey: str = await super().__call__(request)
#         request.state.apikey = apikey
#         return apikey
#
#
# def service_auth(
#     jwt=Depends(KeycloakJwtAuthentication()),  # noqa
#     apikey=Depends(ApiKeyAuthentication()),  # noqa
# ):
#     if not (jwt or apikey):
#         raise AppException.UnauthorizedException(error_message="authentication required")
#
#
# class AccountAuthorization:
#     def __init__(
#         self, redis_service, service_request, allowed_roles: List[AccountRoleEnum] = None
#     ):
#         self.redis_service = redis_service
#         self.service_request = service_request
#         self.allowed_roles = allowed_roles
#
#     async def __call__(self, request: Request):
#         auth_user = self.get_auth_user_from_jwt(
#             verification_id=self.jwt_verification_id(request), request=request
#         )
#         if not auth_user:
#             auth_user = self.get_auth_user_from_apikey(
#                 api_key=self.apikey_verification_id(request)
#             )
#         self.service_request.validate_response(
#             response=auth_user,
#             response_properties=auth_user.keys(),
#             response_schema=USER_ACCOUNT_PROPERTIES,
#         )
#         self._is_account_verified(account=auth_user)
#         self._is_account_role_allowed(auth_user=auth_user)
#         request.state.auth_user = auth_user
#         return auth_user
#
#     def get_auth_user_from_jwt(
#         self, verification_id: Union[str, None], request: Request
#     ):
#         auth_user = self.get_data_in_cache(account_id=verification_id, apikey=None)
#         if not auth_user and verification_id:
#             auth_user = self.request_data(
#                 url=f"{settings.user_service_base_url}/api/v1/users/{verification_id}",
#                 headers={"Authorization": request.headers.get("Authorization")},
#             )
#         return auth_user
#
#     def get_auth_user_from_apikey(self, api_key: Union[str, None]):
#         auth_user = self.get_data_in_cache(account_id=None, apikey=api_key)
#         if not auth_user and api_key:
#             auth_user = self.request_data(
#                 url=f"{settings.user_service_base_url}/api/v1/users/api-key/account/{api_key}"
#             )
#         self._is_apikey_enabled(account=auth_user)
#         return auth_user
#
#     # noinspection PyMethodMayBeStatic
#     def jwt_verification_id(self, request):
#         if hasattr(request.state, "jwt_payload"):
#             return request.state.jwt_payload.get("id")
#         return None
#
#     # noinspection PyMethodMayBeStatic
#     def apikey_verification_id(self, request):
#         if hasattr(request.state, "apikey"):
#             return request.state.apikey
#         return None
#
#     def get_data_in_cache(self, account_id: Union[str, None], apikey: Union[str, None]):
#         if apikey:
#             _, _, encrypted_key = encrypt_string(apikey)
#             account_id: str = self.redis_service.get(name=encrypted_key)
#         data_in_cache = self.redis_service.get(name=account_id if account_id else "")
#         return json.loads(data_in_cache) if data_in_cache else None
#
#     def request_data(self, url: str, headers=None):
#         try:
#             response = self.service_request.breaker_api_call(
#                 url=url, method="get", headers=headers
#             )
#             if response.status_code != 200:
#                 raise AppException.BadRequestException(error_message=response.text)
#             response_data = response.json()
#             return response_data
#         except CircuitBreakerError as exc:
#             raise AppException.InternalServerException(
#                 error_message=f"service {url} not available with error {exc}"
#             )
#
#     # noinspection PyMethodMayBeStatic
#     def _is_apikey_enabled(self, account: dict):
#         if not account.get("api_key_enabled"):
#             raise AppException.BadRequestException(error_message="api key not activated")
#
#     # noinspection PyMethodMayBeStatic
#     def _is_account_verified(self, account: dict):
#         if not account.get("is_verified"):
#             raise AppException.BadRequestException(error_message="account not verified")
#
#     def _is_account_role_allowed(self, auth_user: dict):
#         user_roles = auth_user.get("role") if auth_user.get("role") else []
#         if self.allowed_roles:
#             for role in user_roles:
#                 if role.get("name") in self.allowed_roles:
#                     return None
#             raise AppException.PermissionException(error_message="permission denied")
#         return None
