from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from core.common import common_lib
from models.auth import AuthenticatedUser, LoginResponse
from repositories import AuthRepository
from schemas.auth_schemas import LoginRequest, RefreshTokenRequest

ApiResponse = common_lib.ApiResponse
AuthenticationError = common_lib.AuthenticationError
NotFoundError = common_lib.NotFoundError


class AuthService:
    def __init__(
        self,
        auth_repository: AuthRepository,
        create_access_token,
        create_refresh_token,
        decode_refresh_token,
        access_token_expire_minutes: int,
        refresh_token_expire_days: int,
    ) -> None:
        self.auth_repository = auth_repository
        self.create_access_token = create_access_token
        self.create_refresh_token = create_refresh_token
        self.decode_refresh_token = decode_refresh_token
        self.access_token_expire_minutes = access_token_expire_minutes
        self.refresh_token_expire_days = refresh_token_expire_days

    def login(self, credentials: LoginRequest) -> dict:
        try:
            user = self.auth_repository.find_user_by_username(credentials.username)
            if user is None or user["password"] != credentials.password:
                raise AuthenticationError("Invalid username or password")

            access_token = self.create_access_token(credentials.username, user["roles"])
            refresh_token = self.create_refresh_token(credentials.username, user["roles"])
            refresh_expires_at = datetime.now(timezone.utc) + timedelta(
                days=self.refresh_token_expire_days
            )
            self.auth_repository.revoke_refresh_tokens_by_username(credentials.username)
            self.auth_repository.store_refresh_token(
                username=credentials.username,
                token=refresh_token,
                expires_at=refresh_expires_at,
            )
            response = LoginResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="Bearer",
                expires_in=self.access_token_expire_minutes * 60,
                refresh_expires_in=self.refresh_token_expire_days * 24 * 60 * 60,
                user=AuthenticatedUser(
                    username=credentials.username,
                    roles=user["roles"],
                ),
            )
            return ApiResponse.success_response(
                "Login successful",
                response.model_dump(),
            ).model_dump()
        except Exception as e:
            if isinstance(e, AuthenticationError):
                raise
            raise common_lib.DatabaseError("Database operation failed") from e

    def refresh(self, payload: RefreshTokenRequest) -> dict:
        try:
            token_payload = self.decode_refresh_token(payload.refresh_token)
            stored_token = self.auth_repository.find_active_refresh_token(
                payload.refresh_token
            )
            if stored_token is None:
                raise AuthenticationError("Refresh token is not active")

            username = token_payload["sub"]
            roles = token_payload.get("roles", ["user"])

            user = self.auth_repository.find_user_by_username(username)
            if user is None:
                raise NotFoundError("User not found")

            access_token = self.create_access_token(username, roles)
            refresh_token = self.create_refresh_token(username, roles)
            refresh_expires_at = datetime.now(timezone.utc) + timedelta(
                days=self.refresh_token_expire_days
            )
            self.auth_repository.revoke_refresh_token(payload.refresh_token)
            self.auth_repository.store_refresh_token(
                username=username,
                token=refresh_token,
                expires_at=refresh_expires_at,
            )
            response = LoginResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="Bearer",
                expires_in=self.access_token_expire_minutes * 60,
                refresh_expires_in=self.refresh_token_expire_days * 24 * 60 * 60,
                user=AuthenticatedUser(
                    username=username,
                    roles=roles,
                ),
            )
            return ApiResponse.success_response(
                "Token refreshed successfully",
                response.model_dump(),
            ).model_dump()
        except Exception as e:
            if isinstance(e, (AuthenticationError, NotFoundError)):
                raise
            raise common_lib.DatabaseError("Database operation failed") from e
