from fastapi import APIRouter, Depends, Request

from core.dependencies import get_gateway_service, require_gateway_token
from services.gateway_service import GatewayService

router = APIRouter()


@router.get("/routes")
def list_routes(
    request: Request,
    gateway_service: GatewayService = Depends(get_gateway_service),
):
    require_gateway_token(request)
    return gateway_service.list_routes()


@router.api_route(
    "/{full_path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
)
async def gateway(
    full_path: str,
    request: Request,
    gateway_service: GatewayService = Depends(get_gateway_service),
):
    request_path = f"/{full_path}" if full_path else "/"
    require_gateway_token(request)
    return await gateway_service.forward(request_path, request)
