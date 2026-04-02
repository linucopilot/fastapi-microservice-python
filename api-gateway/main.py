from dataclasses import dataclass
import importlib.util
import sys
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response


app = FastAPI(title="API Gateway")


def _load_common_lib():
    package_dir = Path(__file__).resolve().parents[1] / "common-lib"
    spec = importlib.util.spec_from_file_location(
        "common_lib",
        package_dir / "__init__.py",
        submodule_search_locations=[str(package_dir)],
    )
    if spec is None or spec.loader is None:
        raise ImportError("Unable to load common-lib package")

    module = importlib.util.module_from_spec(spec)
    sys.modules["common_lib"] = module
    spec.loader.exec_module(module)
    return module


common_lib = _load_common_lib()
decode_access_token = common_lib.decode_access_token
extract_bearer_token = common_lib.extract_bearer_token


@dataclass(frozen=True)
class RouteDefinition:
    route_id: str
    path_prefix: str
    target_uri: str
    strip_prefix: bool = True

    def matches(self, request_path: str) -> bool:
        return request_path == self.path_prefix or request_path.startswith(
            f"{self.path_prefix}/"
        )

    def rewrite_path(self, request_path: str) -> str:
        if not self.strip_prefix:
            return request_path or "/"

        rewritten = request_path[len(self.path_prefix) :]
        return rewritten or "/"


ROUTES = [
    RouteDefinition(
        route_id="auth-service",
        path_prefix="/auth-service",
        target_uri="http://auth-service:8001",
    ),
    RouteDefinition(
        route_id="user-service",
        path_prefix="/users-service",
        target_uri="http://user-service:8002",
    ),
    RouteDefinition(
        route_id="chat-service",
        path_prefix="/chat-service",
        target_uri="http://chat-service:8003",
    ),
]

EXCLUDED_RESPONSE_HEADERS = {
    "content-encoding",
    "content-length",
    "transfer-encoding",
    "connection",
}
PUBLIC_PATHS = {"/auth-service/auth/login"}


def resolve_route(path: str) -> RouteDefinition:
    for route in ROUTES:
        if route.matches(path):
            return route
    raise HTTPException(status_code=404, detail=f"No gateway route matched '{path}'")


def filter_request_headers(request: Request) -> dict[str, str]:
    excluded_headers = {"host", "content-length"}
    return {
        key: value
        for key, value in request.headers.items()
        if key.lower() not in excluded_headers
    }


def filter_response_headers(headers: httpx.Headers) -> dict[str, str]:
    return {
        key: value
        for key, value in headers.items()
        if key.lower() not in EXCLUDED_RESPONSE_HEADERS
    }


async def proxy_to_service(
    route: RouteDefinition,
    request: Request,
    downstream_path: str,
):
    target_url = f"{route.target_uri}{downstream_path}"
    async with httpx.AsyncClient(timeout=30.0) as client:
        downstream_response = await client.request(
            method=request.method,
            url=target_url,
            headers=filter_request_headers(request),
            params=dict(request.query_params.multi_items()),
            content=await request.body(),
        )

    return Response(
        content=downstream_response.content,
        status_code=downstream_response.status_code,
        headers=filter_response_headers(downstream_response.headers),
        media_type=downstream_response.headers.get("content-type"),
    )

def require_gateway_token(request: Request) -> dict:
    if request.url.path in PUBLIC_PATHS:
        return {}
    token = extract_bearer_token(request.headers.get("authorization"))
    return decode_access_token(token)


@app.get("/routes")
def list_routes(request: Request):
    require_gateway_token(request)
    return [
        {
            "id": route.route_id,
            "path_prefix": route.path_prefix,
            "target_uri": route.target_uri,
            "strip_prefix": route.strip_prefix,
        }
        for route in ROUTES
    ]


@app.api_route(
    "/{full_path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
)
async def gateway(full_path: str, request: Request):
    request_path = f"/{full_path}" if full_path else "/"
    require_gateway_token(request)
    route = resolve_route(request_path)
    downstream_path = route.rewrite_path(request_path)
    return await proxy_to_service(route, request, downstream_path)
