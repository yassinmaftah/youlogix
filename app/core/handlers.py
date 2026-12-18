from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    AppError,
    NotFoundError,
    ConflictError,
    BusinessRuleError,
    ExternalServiceError,
    ExternalServiceTimeoutError,
)


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(AppError)
    async def handle_app_error(
        request: Request,
        exc: AppError,
    ) -> JSONResponse:

        status_codes = {
            NotFoundError: 404,
            ConflictError: 409,
            BusinessRuleError: 400,
            ExternalServiceError: 502,
            ExternalServiceTimeoutError: 504,
        }

        return JSONResponse(
            status_code=status_codes.get(type(exc), 500),
            content={"detail": str(exc)},
        )
