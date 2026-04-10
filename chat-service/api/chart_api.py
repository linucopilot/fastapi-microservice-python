from fastapi import APIRouter, Depends

from core.dependencies import get_chat_service, require_current_user
from schemas.chat import ChatRequest
from services.chat_service import ChatService

router = APIRouter(tags=["chat"])


@router.get("/welcome")
def welcome(chat_service: ChatService = Depends(get_chat_service)):
    return chat_service.welcome()


@router.post("/chat")
def chat(
    payload: ChatRequest,
    current_user: dict = Depends(require_current_user),
    chat_service: ChatService = Depends(get_chat_service),
):
    return chat_service.chat(payload)
