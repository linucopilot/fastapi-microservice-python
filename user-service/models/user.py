from pydantic import BaseModel


class UserListItem(BaseModel):
    id: int
    userName: str | None = None
    email: str | None = None
    fullName: str | None = None
    branchCoode: str | None = None
    employeeId: str | None = None
    role: str | None = None
    enabled: bool | None = None


class UserDetail(BaseModel):
    id: int
    username: str | None = None
    email: str | None = None
    fullName: str | None = None
    branchCode: str | None = None
    employeeId: str | None = None
    role: str | None = None
    enabled: bool | None = None


class UserListResponse(BaseModel):
    items: list[UserListItem]
    page: int
    size: int
    total: int
