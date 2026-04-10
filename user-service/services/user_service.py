from fastapi import HTTPException

from models.user import UserDetail, UserListItem, UserListResponse
from repositories import UserRepository
from schemas.user_schemas import UserListRequest, UserRequest


class UserService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    def list_users(self, payload: UserListRequest) -> dict:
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
        return response.model_dump()

    def get_user_by_id(self, payload: UserRequest) -> dict:
        user = self.user_repository.select_user_by_id(payload.user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        return UserDetail.model_validate(user).model_dump()
