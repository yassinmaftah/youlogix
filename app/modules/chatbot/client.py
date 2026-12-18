import logging

import httpx

from app.core.config import settings
from app.core.exceptions import (
    ExternalServiceError,
    ExternalServiceTimeoutError,
)


logger = logging.getLogger(__name__)


class LLMClient:

    def __init__(self):
        self.api_url = settings.LLM_API_URL
        self.model = settings.LLM_MODEL
        self.api_key = settings.LLM_API_KEY
        self.timeout = settings.LLM_TIMEOUT

    async def generate(
        self,
        messages: list[dict[str, str]],
    ) -> dict:

        headers = {
            "Content-Type": "application/json",
        }

        if self.api_key:
            headers["Authorization"] = (
                f"Bearer {self.api_key}"
            )

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 256,
        }

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:

                response = await client.post(
                    self.api_url,
                    json=payload,
                    headers=headers,
                )

                response.raise_for_status()

                return response.json()

        except httpx.TimeoutException as exc:
            logger.error("LLM request timed out")

            raise ExternalServiceTimeoutError(
                "The chatbot response timed out"
            ) from exc

        except httpx.HTTPStatusError as exc:
            logger.error(
                "LLM server returned HTTP %s",
                exc.response.status_code,
            )

            raise ExternalServiceError(
                "The chatbot service returned an error"
            ) from exc

        except httpx.RequestError as exc:
            logger.error("LLM connection failed")

            raise ExternalServiceError(
                "The chatbot service is unavailable"
            ) from exc

        except ValueError as exc:
            logger.error("Invalid LLM JSON response")

            raise ExternalServiceError(
                "Invalid chatbot response"
            ) from exc
