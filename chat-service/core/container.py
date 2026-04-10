from fastapi import FastAPI

from api.routes.chat import router as chat_router
from services.chat_service import ChatService


def create_app() -> FastAPI:
    app = FastAPI()
    app.state.chat_service = ChatService()
    app.include_router(chat_router)
    return app
