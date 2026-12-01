"""Unified error envelope for FastAPI.

Python equivalent of `ErrorHandler.ts`: every error returns the same JSON shape:

    {
      "error": {
        "code": "validation_error",
        "message": "Invalid request payload",
        "details": [...],          # optional, validation errors only
        "request_id": "ab12..."     # correlated with X-Request-ID header
      }
    }

Register once in main.py:
    from app.middleware.error_handler import register_exception_handlers
    register_exception_handlers(app)
"""

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .request_context import get_request_id

logger = logging.getLogger("error")


def _envelope(
    code: str,
    message: str,
    status: int,
    details=None,
    request_id: str | None = None,
) -> JSONResponse:
    error: dict = {"code": code, "message": message}
    if details is not None:
        error["details"] = details
    if request_id:
        error["request_id"] = request_id
    return JSONResponse(status_code=status, content={"error": error})


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def _http_exception_handler(request: Request, exc: HTTPException):
        return _envelope(
            code="http_error",
            message=str(exc.detail),
            status=exc.status_code,
            request_id=get_request_id(),
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_exception_handler(request: Request, exc: RequestValidationError):
        return _envelope(
            code="validation_error",
            message="Invalid request payload",
            status=422,
            details=exc.errors(),
            request_id=get_request_id(),
        )

    @app.exception_handler(Exception)
    async def _unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception(
            "Unhandled exception on %s %s", request.method, request.url.path
        )
        return _envelope(
            code="internal_error",
            message="Internal server error",
            status=500,
            request_id=get_request_id(),
        )
