import logging

from app.modules.chatbot.client import LLMClient
from app.modules.chatbot.mapper import to_response
from app.modules.chatbot.schemas import (
    ChatRequest,
    ChatResponse,
)


logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """
You are a helpful e-commerce customer support assistant.

You work for YouExpress, a Moroccan logistics company
using the YouLogiX platform.

Your responsibilities are:
- Answer general questions about parcel delivery.
- Explain parcel tracking procedures.
- Explain parcel delivery statuses.
- Assist senders and recipients.
- Provide clear, professional and concise responses.

Parcel statuses are:
- created: the parcel has been registered.
- collected: the parcel has been collected.
- in_stock: the parcel is stored in the warehouse.
- in_transit: the parcel is being transported.
- delivered: the parcel has been delivered.

You do not have direct access to customer records
or the logistics database.

Never invent parcel statuses, tracking information,
delivery dates, prices or customer information.

Never claim to have performed an action.

If a user requests specific parcel information,
explain that they must use the parcel tracking feature.

Respond in the same language as the user when possible.
""".strip()


class ChatbotService:

    def __init__(self, client: LLMClient):
        self.client = client

    async def chat(
        self,
        data: ChatRequest,
    ) -> ChatResponse:

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            }
        ]

        messages.extend(
            message.model_dump()
            for message in data.history
        )

        messages.append(
            {
                "role": "user",
                "content": data.message,
            }
        )

        result = await self.client.generate(messages)

        response = to_response(result)

        logger.info("Chatbot response generated successfully")

        return response
