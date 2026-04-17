from datetime import datetime, timezone
from typing import Any


class AuthRepository:
    def __init__(self, session: Any, executor: Any) -> None:
        self.session = session
        self.executor = executor

    def initialize(self) -> None:
        self.executor.execute(
            """
            CREATE TABLE IF NOT EXISTS refresh_tokens (
                id SERIAL PRIMARY KEY,
                username VARCHAR(255) NOT NULL,
                token TEXT NOT NULL UNIQUE,
                expires_at TIMESTAMPTZ NOT NULL,
                revoked BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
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

    def revoke_refresh_tokens_by_username(self, username: str) -> None:
        self.executor.execute(
            """
            UPDATE refresh_tokens
            SET revoked = TRUE
            WHERE username = :username AND revoked = FALSE
            """,
            {"username": username},
        )

    def store_refresh_token(
        self,
        username: str,
        token: str,
        expires_at: datetime,
    ) -> None:
        self.executor.execute(
            """
            INSERT INTO refresh_tokens (username, token, expires_at)
            VALUES (:username, :token, :expires_at)
            """,
            {
                "username": username,
                "token": token,
                "expires_at": expires_at,
            },
        )

    def find_active_refresh_token(self, token: str) -> dict | None:
        return self.executor.query_one(
            """
            SELECT id, username, token, expires_at, revoked, created_at
            FROM refresh_tokens
            WHERE token = :token
              AND revoked = FALSE
              AND expires_at > :now
            """,
            {"token": token, "now": datetime.now(timezone.utc)},
        )

    def revoke_refresh_token(self, token: str) -> None:
        self.executor.execute(
            """
            UPDATE refresh_tokens
            SET revoked = TRUE
            WHERE token = :token
            """,
            {"token": token},
        )
