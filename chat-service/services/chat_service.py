import os

from fastapi import HTTPException
from openai import OpenAI

from core.common import common_lib
from models.chat import ChatResponse
from schemas.chat import ChatRequest

ApiResponse = common_lib.ApiResponse
ValidationError = common_lib.ValidationError


class ChatService:
    def welcome(self) -> dict:
        return ApiResponse.success_response(
            "Welcome to chat-service",
            {"service": "chat-service"},
        ).model_dump()

    def get_client(self) -> OpenAI:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValidationError("OPENAI_API_KEY is not configured for chat-service")
        return OpenAI(api_key=api_key)

    def chat(self, payload: ChatRequest) -> dict:
        try:
            client = self.get_client()
            response = client.chat.completions.create(
                model="gpt-5.3",
                messages=[{"role": "user", "content": payload.message}],
            )
            result = ChatResponse(response=response.choices[0].message.content)
            return ApiResponse.success_response(
                "Chat completed successfully",
                result.model_dump(),
            ).model_dump()
        except Exception as e:
            if isinstance(e, ValidationError):
                raise
            raise common_lib.DatabaseError("External service error") from e
