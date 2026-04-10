from fastapi import Request

from services.user_service import UserService


def get_user_service(request: Request) -> UserService:
    return request.app.state.user_service


def require_current_user(request: Request):
    security = request.app.state.security
    return security.require_current_user(request.headers.get("authorization"))
