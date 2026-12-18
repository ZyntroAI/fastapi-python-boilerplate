from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.security import JWTError, decode_access_token
from app.models.audit_log import AuditLog

logger = logging.getLogger(__name__)

_SENSITIVE_FIELDS = {"password", "token", "access_token", "refresh_token"}
_SKIP_PATHS = {"/", "/health", "/openapi.json", "/docs", "/redoc"}
_MAX_BODY_PREVIEW_BYTES = 10_000


def _redact_preview(body: bytes) -> Any:
    if not body or len(body) >= _MAX_BODY_PREVIEW_BYTES:
        return None
    try:
        parsed = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return "[unparseable]"
    if isinstance(parsed, dict):
        return {
            key: "[REDACTED]" if key in _SENSITIVE_FIELDS else value
            for key, value in parsed.items()
        }
    return parsed


class AuditLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if path in _SKIP_PATHS or path.startswith("/static"):
            return await call_next(request)

        ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "")
        method = request.method

        user_id = None
        auth_header = request.headers.get("authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:].strip()
            try:
                payload = decode_access_token(token)
                user_id = payload.get("sub")
            except (JWTError, RuntimeError):
                user_id = None

        request_preview = None
        if method in {"POST", "PUT", "PATCH"}:
            content_type = request.headers.get("content-type", "")
            if "application/json" in content_type:
                body = await request.body()
                request_preview = _redact_preview(body)

        response = await call_next(request)

        session_factory = getattr(request.app.state, "session_factory", None)
        if session_factory is None:
            return response

        parts = path.split("/")
        resource_type = parts[2] if len(parts) > 2 else None

        try:
            async with session_factory() as db:
                log = AuditLog(
                    user_id=user_id,
                    action=f"{method} {path}",
                    resource_type=resource_type,
                    ip_address=ip,
                    user_agent=user_agent[:500],
                    request_data=request_preview,
                    response_status=response.status_code,
                    created_at=datetime.now(timezone.utc),
                )
                db.add(log)
                await db.commit()
        except Exception:
            logger.exception("Failed to write audit log", extra={"path": path, "method": method})

        return response
