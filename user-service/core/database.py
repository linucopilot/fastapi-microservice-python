import time

from psycopg import OperationalError, connect
from psycopg.rows import dict_row

from core.common import common_lib
from core.config import MAPPER_PATH, get_database_settings
from repositories import UserRepository


def create_connection():
    return connect(
        **get_database_settings(),
        row_factory=dict_row,
    )


def create_user_repository() -> UserRepository:
    registry = common_lib.MapperRegistry()
    registry.register_mapper(MAPPER_PATH)
    executor = common_lib.DBAPIExecutor(create_connection)
    session = common_lib.SqlSession(registry, executor)
    repository = UserRepository(session, executor)
    initialize_repository(repository)
    return repository


def initialize_repository(repository: UserRepository) -> None:
    last_error = None
    for _ in range(10):
        try:
            repository.initialize()
            return
        except OperationalError as exc:
            last_error = exc
            time.sleep(2)
    raise RuntimeError("Unable to connect to PostgreSQL for user-service") from last_error
