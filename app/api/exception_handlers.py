from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.core.exceptions import AppError, HookExecutionError

logger = logging.getLogger(__name__)

PROBLEM_MEDIA_TYPE = "application/problem+json"


def _build_problem_response(
    request: Request,
    *,
    status_code: int,
    title: str,
    detail: str,
    error_type: str = "about:blank",
    code: str | None = None,
    errors: Any = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None) or request.headers.get("X-Request-Id")
    body: dict[str, Any] = {
        "type": error_type,
        "title": title,
        "status": status_code,
        "detail": detail,
        "instance": str(request.url.path),
    }
    if code:
        body["code"] = code
    if request_id:
        body["request_id"] = request_id
    if errors is not None:
        body["errors"] = errors

    response_headers = dict(headers or {})
    if request_id:
        response_headers.setdefault("X-Request-Id", str(request_id))

    return JSONResponse(
        status_code=status_code,
        content=body,
        media_type=PROBLEM_MEDIA_TYPE,
        headers=response_headers,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register centralized exception handlers on the FastAPI application."""

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        log_fn = logger.error if exc.status_code >= 500 else logger.warning
        log_fn(
            "Application error handled",
            extra={
                "path": str(request.url.path),
                "method": request.method,
                "status_code": exc.status_code,
                "code": exc.code,
                "extra": exc.extra,
            },
        )
        return _build_problem_response(
            request,
            status_code=exc.status_code,
            title=exc.title,
            detail=exc.detail,
            error_type=exc.error_type,
            code=exc.code,
        )

    @app.exception_handler(HTTPException)
    async def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
        detail = exc.detail if isinstance(exc.detail, str) else "HTTP request error"
        errors = exc.detail if not isinstance(exc.detail, str) else None
        return _build_problem_response(
            request,
            status_code=exc.status_code,
            title="HTTP Error",
            detail=detail,
            code=f"HTTP_{exc.status_code}",
            errors=errors,
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        logger.warning(
            "Request validation failed",
            extra={
                "path": str(request.url.path),
                "method": request.method,
                "error_count": len(exc.errors()),
            },
        )
        return _build_problem_response(
            request,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            title="Validation Error",
            detail="One or more request parameters failed validation.",
            error_type="https://errors.zyntro.ai/validation-error",
            code="VALIDATION_ERROR",
            errors=exc.errors(),
        )

    @app.exception_handler(SQLAlchemyError)
    async def handle_database_error(request: Request, exc: SQLAlchemyError) -> JSONResponse:
        logger.error(
            "Database error occurred while handling request",
            extra={
                "path": str(request.url.path),
                "method": request.method,
                "error_type": type(exc).__name__,
            },
            exc_info=True,
        )
        return _build_problem_response(
            request,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            title="Database Error",
            detail="A database error occurred while processing the request.",
            error_type="https://errors.zyntro.ai/database-error",
            code="DATABASE_ERROR",
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "Unhandled exception caught by global handler",
            extra={
                "path": str(request.url.path),
                "method": request.method,
                "error_type": type(exc).__name__,
            },
            exc_info=True,
        )
        return _build_problem_response(
            request,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            title="Internal Server Error",
            detail="An unexpected internal error occurred.",
            error_type="https://errors.zyntro.ai/internal-error",
            code="INTERNAL_SERVER_ERROR",
        )


def raise_hook_error(exc: Exception, *, event: str, hook_name: str | None = None) -> None:
    """Helper to convert a fail-closed hook exception into HookExecutionError."""
    if isinstance(exc, AppError):
        raise exc
    raise HookExecutionError(
        detail=f"Hook '{hook_name or 'unknown'}' failed for event '{event}'.",
        event=event,
        hook_name=hook_name,
    ) from exc
