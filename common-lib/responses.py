from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    success: bool
    message: str
    data: T | None = None

    @classmethod
    def success_response(cls, message: str, data: T) -> "ApiResponse[T]":
        return cls(success=True, message=message, data=data)

    @classmethod
    def success_message(cls, message: str) -> "ApiResponse[None]":
        return cls(success=True, message=message, data=None)

    @classmethod
    def failure(cls, message: str) -> "ApiResponse[None]":
        return cls(success=False, message=message, data=None)
