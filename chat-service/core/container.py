from fastapi import FastAPI

from api.chart_api import router as chat_router
from services.chat_service import ChatService
from core.common import common_lib


def create_app() -> FastAPI:
    app = FastAPI()
    app.state.chat_service = ChatService()
    app.include_router(chat_router)

    # Add global exception handlers
    common_lib.add_global_exception_handlers(app)

    return app
