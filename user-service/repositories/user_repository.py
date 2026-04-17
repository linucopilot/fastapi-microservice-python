from typing import Any


class UserRepository:
    def __init__(self, session: Any, executor: Any) -> None:
        self.session = session
        self.executor = executor

    def initialize(self) -> None:
        self.executor.query_one("SELECT 1 AS ready FROM users LIMIT 1")

    def select_users(
        self,
        username: str | None = None,
        email: str | None = None,
        page: int = 1,
        size: int = 10,
    ) -> list[dict]:
        offset = (page - 1) * size
        return self.session.select_list(
            "UserMapper.selectUsers",
            {
                "username": username,
                "email": email,
                "limit": size,
                "offset": offset,
            },
        )

    def count_users(
        self,
        username: str | None = None,
        email: str | None = None,
    ) -> int:
        result = self.session.select_one(
            "UserMapper.countUsers",
            {
                "username": username,
                "email": email,
            },
        )
        return int(result["total"]) if result else 0

    def select_user_by_id(self, user_id: int) -> dict | None:
        return self.session.select_one(
            "UserMapper.selectUserById",
            {"user_id": user_id},
        )

    def select_user_by_username(self, username: str) -> dict | None:
        return self.session.select_one(
            "UserMapper.selectUserByUsername",
            {"username": username},
        )
