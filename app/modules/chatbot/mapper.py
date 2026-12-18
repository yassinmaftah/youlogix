from app.core.exceptions import ExternalServiceError
from app.modules.chatbot.schemas import ChatResponse


def to_response(data: dict) -> ChatResponse:

    try:
        content = data["choices"][0]["message"]["content"]
        model = data["model"]

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Empty model response")

        return ChatResponse(
            response=content.strip(),
            model=model,
        )

    except (KeyError, IndexError, TypeError, ValueError) as exc:

        raise ExternalServiceError(
            "Invalid response from the language model"
        ) from exc
