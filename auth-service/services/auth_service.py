from fastapi import HTTPException

from models.auth import AuthenticatedUser, LoginResponse
from repositories import AuthRepository
from schemas.auth_schemas import LoginRequest


class AuthService:
    def __init__(
        self,
        auth_repository: AuthRepository,
        create_access_token,
        access_token_expire_minutes: int,
    ) -> None:
        self.auth_repository = auth_repository
        self.create_access_token = create_access_token
        self.access_token_expire_minutes = access_token_expire_minutes

    def login(self, credentials: LoginRequest) -> dict:
        user = self.auth_repository.find_user_by_username(credentials.username)
        if user is None or user["password"] != credentials.password:
            raise HTTPException(status_code=401, detail="Invalid username or password")

        token = self.create_access_token(credentials.username, user["roles"])
        response = LoginResponse(
            access_token=token,
            token_type="Bearer",
            expires_in=self.access_token_expire_minutes * 60,
            user=AuthenticatedUser(
                username=credentials.username,
                roles=user["roles"],
            ),
        )
        return response.model_dump()
