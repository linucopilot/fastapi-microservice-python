import httpx
from fastapi import HTTPException, Request
from fastapi.responses import Response

from core.common import common_lib
from core.config import EXCLUDED_RESPONSE_HEADERS, ROUTES
from models.route import RouteDefinition, RouteInfo

ApiResponse = common_lib.ApiResponse
NotFoundError = common_lib.NotFoundError


class GatewayService:
    def resolve_route(self, path: str) -> RouteDefinition:
        for route in ROUTES:
            if route.matches(path):
                return route
        raise NotFoundError(f"No gateway route matched '{path}'")

    def filter_request_headers(self, request: Request) -> dict[str, str]:
        excluded_headers = {"host", "content-length"}
        return {
            key: value
            for key, value in request.headers.items()
            if key.lower() not in excluded_headers
        }

    def filter_response_headers(self, headers: httpx.Headers) -> dict[str, str]:
        return {
            key: value
            for key, value in headers.items()
            if key.lower() not in EXCLUDED_RESPONSE_HEADERS
        }

    async def proxy_to_service(
        self,
        route: RouteDefinition,
        request: Request,
        downstream_path: str,
    ):
        try:
            target_url = f"{route.target_uri}{downstream_path}"
            async with httpx.AsyncClient(timeout=30.0) as client:
                downstream_response = await client.request(
                    method=request.method,
                    url=target_url,
                    headers=self.filter_request_headers(request),
                    params=dict(request.query_params.multi_items()),
                    content=await request.body(),
                )

            return Response(
                content=downstream_response.content,
                status_code=downstream_response.status_code,
                headers=self.filter_response_headers(downstream_response.headers),
                media_type=downstream_response.headers.get("content-type"),
            )
        except Exception as e:
            raise common_lib.DatabaseError("Service proxy error") from e

    def list_routes(self) -> dict:
        routes = [
            RouteInfo(
                id=route.route_id,
                path_prefix=route.path_prefix,
                target_uri=route.target_uri,
                strip_prefix=route.strip_prefix,
            ).model_dump()
            for route in ROUTES
        ]
        return ApiResponse.success_response(
            "Routes fetched successfully",
            routes,
        ).model_dump()

    async def forward(self, request_path: str, request: Request):
        route = self.resolve_route(request_path)
        downstream_path = route.rewrite_path(request_path)
        return await self.proxy_to_service(route, request, downstream_path)
