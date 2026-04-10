from fastapi import Request

from core.common import common_lib
from core.config import PUBLIC_PATHS
from services.gateway_service import GatewayService

decode_access_token = common_lib.decode_access_token
extract_bearer_token = common_lib.extract_bearer_token


def require_gateway_token(request: Request) -> dict:
    if request.url.path in PUBLIC_PATHS:
        return {}
    token = extract_bearer_token(request.headers.get("authorization"))
    return decode_access_token(token)


def get_gateway_service(request: Request) -> GatewayService:
    return request.app.state.gateway_service
