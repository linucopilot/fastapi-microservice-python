from fastapi import FastAPI

from api.auth_api import router as auth_router
from core.common import common_lib
from core.database import create_auth_repository
from services.auth_service import AuthService


def create_app() -> FastAPI:
    app = FastAPI()

    auth_repository = create_auth_repository()
    auth_service = AuthService(
        auth_repository=auth_repository,
        create_access_token=common_lib.create_access_token,
        create_refresh_token=common_lib.create_refresh_token,
        decode_refresh_token=common_lib.decode_refresh_token,
        access_token_expire_minutes=common_lib.ACCESS_TOKEN_EXPIRE_MINUTES,
        refresh_token_expire_days=common_lib.REFRESH_TOKEN_EXPIRE_DAYS,
    )

    app.state.auth_repository = auth_repository
    app.state.auth_service = auth_service
    app.include_router(auth_router)

    # Add global exception handlers
    common_lib.add_global_exception_handlers(app)

    return app
