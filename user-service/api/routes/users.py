from fastapi import APIRouter, Depends

from core.dependencies import get_user_service, require_current_user
from schemas.user import UserListRequest, UserRequest
from services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/selectUser")
def list_users(
    payload: UserListRequest,
    current_user: dict = Depends(require_current_user),
    user_service: UserService = Depends(get_user_service),
):
    return user_service.list_users(payload)


@router.post("/selectById")
def get_user(
    payload: UserRequest,
    user_service: UserService = Depends(get_user_service),
):
    return user_service.get_user_by_id(payload)


@router.get("/health")
def health():
    return {"message": "User service is healthy"}
