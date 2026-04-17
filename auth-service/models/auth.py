from pydantic import BaseModel


class AuthenticatedUser(BaseModel):
    username: str
    roles: list[str]


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int
    refresh_expires_in: int
    user: AuthenticatedUser
