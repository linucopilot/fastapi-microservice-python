from fastapi import Request

from core.common import common_lib
from services.chat_service import ChatService


require_current_user = common_lib.require_current_user


def get_chat_service(request: Request) -> ChatService:
    return request.app.state.chat_service
