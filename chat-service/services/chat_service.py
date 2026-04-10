import os

from fastapi import HTTPException
from openai import OpenAI

from models.chat import ChatResponse
from schemas.chat import ChatRequest


class ChatService:
    def welcome(self) -> dict:
        return {
            "message": "Welcome to chat-service",
            "service": "chat-service",
        }

    def get_client(self) -> OpenAI:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise HTTPException(
                status_code=503,
                detail="OPENAI_API_KEY is not configured for chat-service",
            )
        return OpenAI(api_key=api_key)

    def chat(self, payload: ChatRequest) -> dict:
        client = self.get_client()
        response = client.chat.completions.create(
            model="gpt-5.3",
            messages=[{"role": "user", "content": payload.message}],
        )
        result = ChatResponse(response=response.choices[0].message.content)
        return result.model_dump()
