from fastapi import FastAPI

from api.user_api import router as user_router
from core.common import common_lib
from core.database import create_user_repository
from services.user_service import UserService


def create_app() -> FastAPI:
    app = FastAPI()

    user_repository = create_user_repository()
    user_service = UserService(user_repository)

    app.state.user_repository = user_repository
    app.state.user_service = user_service
    app.state.security = common_lib
    app.include_router(user_router)

    # Add global exception handlers
    common_lib.add_global_exception_handlers(app)

    return app
