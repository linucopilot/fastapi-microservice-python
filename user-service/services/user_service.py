from fastapi import HTTPException

from core.common import common_lib
from repositories import UserRepository
from schemas.user_request import UserListRequest, UserRequest
from schemas.user_response import UserDetail, UserListItem, UserListResponse

ApiResponse = common_lib.ApiResponse
NotFoundError = common_lib.NotFoundError
AuthenticationError = common_lib.AuthenticationError
DatabaseError = common_lib.DatabaseError


class UserService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    def list_users(self, payload: UserListRequest) -> dict:
        try:
            users = self.user_repository.select_users(
                username=payload.username,
                email=payload.email,
                page=payload.page,
                size=payload.size,
            )
            total = self.user_repository.count_users(
                username=payload.username,
                email=payload.email,
            )
            response = UserListResponse(
                items=[UserListItem.model_validate(user) for user in users],
                page=payload.page,
                size=payload.size,
                total=total,
            )
            return ApiResponse.success_response(
                "Users fetched successfully",
                response.model_dump(),
            ).model_dump()
        except Exception as e:
            raise DatabaseError("Database operation failed") from e

    def get_user_by_id(self, payload: UserRequest) -> dict:
        try:
            user = self.user_repository.select_user_by_id(payload.user_id)
            if user is None:
                raise NotFoundError("User not found")
            return ApiResponse.success_response(
                "User fetched successfully",
                UserDetail.model_validate(user).model_dump(),
            ).model_dump()
        except Exception as e:
            if isinstance(e, NotFoundError):
                raise
            raise DatabaseError("Database operation failed") from e

    def get_current_user_profile(self, current_user: dict) -> dict:
        username = current_user.get("sub")
        if not username:
            raise AuthenticationError("Invalid access token payload")

        try:
            user = self.user_repository.select_user_by_username(username)
            if user is None:
                raise NotFoundError("Current user not found")

            return ApiResponse.success_response(
                "Current user fetched successfully",
                UserDetail.model_validate(user).model_dump(),
            ).model_dump()
        except Exception as e:
            if isinstance(e, (AuthenticationError, NotFoundError)):
                raise
            raise DatabaseError("Database operation failed") from e
