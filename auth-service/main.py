import importlib.util
import os
import sys
import time
from pathlib import Path

from fastapi import FastAPI
from psycopg import connect
from psycopg import OperationalError
from psycopg.rows import dict_row

from controllers.auth_controller import router as auth_router
from repositories import AuthRepository

app = FastAPI()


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
ACCESS_TOKEN_EXPIRE_MINUTES = common_lib.ACCESS_TOKEN_EXPIRE_MINUTES
SqlSession = common_lib.SqlSession
create_access_token = common_lib.create_access_token

BASE_DIR = Path(__file__).resolve().parent
MAPPER_PATH = BASE_DIR / "mappers" / "auth_mapper.xml"


def _create_connection():
    return connect(
        host=os.getenv("AUTH_DB_HOST", "localhost"),
        port=int(os.getenv("AUTH_DB_PORT", "5432")),
        dbname=os.getenv("AUTH_DB_NAME", "spring_microservice"),
        user=os.getenv("AUTH_DB_USER", "postgres"),
        password=os.getenv("AUTH_DB_PASSWORD", "postgres"),
        row_factory=dict_row,
    )


def _initialize_repository(repository: AuthRepository) -> None:
    last_error = None
    for _ in range(10):
        try:
            repository.initialize()
            return
        except OperationalError as exc:
            last_error = exc
            time.sleep(2)
    raise RuntimeError("Unable to connect to PostgreSQL for auth-service") from last_error


registry = MapperRegistry()
registry.register_mapper(MAPPER_PATH)
executor = DBAPIExecutor(_create_connection)
session = SqlSession(registry, executor)
auth_repository = AuthRepository(session, executor)
_initialize_repository(auth_repository)

app.state.auth_repository = auth_repository
app.state.create_access_token = create_access_token
app.state.access_token_expire_minutes = ACCESS_TOKEN_EXPIRE_MINUTES
app.include_router(auth_router)
