from typing import Any


class AuthRepository:
    def __init__(self, session: Any, executor: Any) -> None:
        self.session = session
        self.executor = executor

    def initialize(self) -> None:
        self.executor.query_one("SELECT 1 AS ready FROM users LIMIT 1")

    def find_user_by_username(self, username: str) -> dict | None:
        user = self.session.select_one(
            "AuthMapper.selectUserByUsername",
            {"username": username},
        )
        if user is None:
            return None
        user["roles"] = ["user"]
        return user
