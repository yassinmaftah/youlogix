from fastapi import Depends

from app.modules.chatbot.client import LLMClient
from app.modules.chatbot.service import ChatbotService


def get_llm_client() -> LLMClient:

    return LLMClient()


def get_chatbot_service(
    client: LLMClient = Depends(get_llm_client),
) -> ChatbotService:

    return ChatbotService(client)
