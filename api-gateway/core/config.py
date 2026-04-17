from models.route import RouteDefinition


EXCLUDED_RESPONSE_HEADERS = {
    "content-encoding",
    "content-length",
    "transfer-encoding",
    "connection",
}
PUBLIC_PATHS = {
    "/auth-service/auth/login",
    "/auth-service/auth/refresh",
    "/users-service/users/health",
}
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
