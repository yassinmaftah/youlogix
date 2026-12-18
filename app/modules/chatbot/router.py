from fastapi import APIRouter, Depends

from app.modules.chatbot.dependencies import get_chatbot_service
from app.modules.chatbot.schemas import (
    ChatRequest,
    ChatResponse,
)
from app.modules.chatbot.service import ChatbotService


router = APIRouter(
    prefix="/chatbot",
    tags=["Chatbot"],
)


@router.post(
    "/chat",
    response_model=ChatResponse,
    responses={
        502: {"description": "Chatbot service unavailable"},
        504: {"description": "Chatbot response timed out"},
    },
)
async def chat(
    data: ChatRequest,
    service: ChatbotService = Depends(get_chatbot_service),
) -> ChatResponse:

    return await service.chat(data)
