import importlib.util
import os
import sys
import time
from pathlib import Path

from fastapi import FastAPI
from psycopg import OperationalError
from psycopg import connect
from psycopg.rows import dict_row

from controllers.user_controller import router as user_router
from repositories import UserRepository


def _load_common_lib():
    package_dir = Path(__file__).resolve().parents[1] / "common-lib"
    spec = importlib.util.spec_from_file_location(
        "common_lib",
        package_dir / "__init__.py",
        submodule_search_locations=[str(package_dir)],
    )
    if spec is None or spec.loader is None:
        raise ImportError("Unable to load common-lib package")

    module = importlib.util.module_from_spec(spec)
    sys.modules["common_lib"] = module
    spec.loader.exec_module(module)
    return module


common_lib = _load_common_lib()
DBAPIExecutor = common_lib.DBAPIExecutor
MapperRegistry = common_lib.MapperRegistry
SqlSession = common_lib.SqlSession

BASE_DIR = Path(__file__).resolve().parent
MAPPER_PATH = BASE_DIR / "mappers" / "user_mapper.xml"


def _create_connection():
    return connect(
        host=os.getenv("USER_DB_HOST", "localhost"),
        port=int(os.getenv("USER_DB_PORT", "5432")),
        dbname=os.getenv("USER_DB_NAME", "spring_microservice"),
        user=os.getenv("USER_DB_USER", "postgres"),
        password=os.getenv("USER_DB_PASSWORD", "postgres"),
        row_factory=dict_row,
    )


def _initialize_repository(repository: UserRepository) -> None:
    last_error = None
    for _ in range(10):
        try:
            repository.initialize()
            return
        except OperationalError as exc:
            last_error = exc
            time.sleep(2)
    raise RuntimeError("Unable to connect to PostgreSQL for user-service") from last_error


registry = MapperRegistry()
registry.register_mapper(MAPPER_PATH)
executor = DBAPIExecutor(_create_connection)
session = SqlSession(registry, executor)
user_repository = UserRepository(session, executor)
_initialize_repository(user_repository)

app = FastAPI()
app.state.user_repository = user_repository
app.state.security = common_lib
app.include_router(user_router)
