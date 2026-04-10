from pydantic import BaseModel, Field


class UserListRequest(BaseModel):
    username: str | None = None
    email: str | None = None
    page: int = Field(default=1, ge=1)
    size: int = Field(default=10, ge=1, le=100)


class UserRequest(BaseModel):
    user_id: int | None = None
