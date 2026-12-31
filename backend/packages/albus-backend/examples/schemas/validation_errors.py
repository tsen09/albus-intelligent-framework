"""Optional application-level handler for public validation errors."""

from albus.backend.schemas import ErrorResponse
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def install_validation_handler(app: FastAPI) -> None:
    """Apply to all routes. Customize the envelope for your application."""

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        error = ErrorResponse(
            code="validation_error",
            message="Check the submitted fields and try again.",
        )
        return JSONResponse(
            status_code=422, content=error.model_dump(exclude_none=True)
        )
