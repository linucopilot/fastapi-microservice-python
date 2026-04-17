from fastapi import APIRouter, Depends

from core.common import common_lib
from core.dependencies import get_user_service, require_current_user
from schemas.request.user_request import UserListRequest, UserRequest
from services.user_service import UserService

ApiResponse = common_lib.ApiResponse

router = APIRouter(tags=["users"])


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


@router.get("/me")
def get_current_user_profile(
    current_user: dict = Depends(require_current_user),
    user_service: UserService = Depends(get_user_service),
):
    return user_service.get_current_user_profile(current_user)


@router.get("/health")
def health():
    return ApiResponse.success_message("User service is healthy").model_dump()
