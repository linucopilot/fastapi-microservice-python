from fastapi import APIRouter, Depends

from core.dependencies import get_auth_service
from schemas.auth_schemas import LoginRequest
from services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(
    credentials: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    return auth_service.login(credentials)
