import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
MAPPER_PATH = BASE_DIR / "mappers" / "auth_mapper.xml"


def get_database_settings() -> dict[str, str | int]:
    return {
        "host": os.getenv("AUTH_DB_HOST", "localhost"),
        "port": int(os.getenv("AUTH_DB_PORT", "5432")),
        "dbname": os.getenv("AUTH_DB_NAME", "spring_microservice"),
        "user": os.getenv("AUTH_DB_USER", "postgres"),
        "password": os.getenv("AUTH_DB_PASSWORD", "postgres"),
    }
