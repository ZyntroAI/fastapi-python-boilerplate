"""Request ID propagation (pure ASGI).

- Accepts an inbound ``X-Request-ID`` only when it matches a safe pattern; otherwise
  generates a new one. Untrusted values are never echoed or logged as-is.
- Exposes the id via ``get_request_id()`` (ContextVar) and ``request.state.request_id``.
- Adds the header to every HTTP response, including error responses.
- Pure ASGI: avoids BaseHTTPMiddleware's response-streaming and background-task quirks.
"""

from __future__ import annotations

import re
import uuid
from contextvars import ContextVar
from typing import Final

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

REQUEST_ID_HEADER: Final[str] = "X-Request-ID"
_REQUEST_ID_HEADER_BYTES: Final[bytes] = b"x-request-id"
_VALID_REQUEST_ID: Final[re.Pattern[str]] = re.compile(r"[A-Za-z0-9._\-]{1,128}")
_request_id_ctx: ContextVar[str | None] = ContextVar("request_id", default=None)


def get_request_id() -> str | None:
    """Return the id of the request being handled, or ``None`` outside a request."""
    return _request_id_ctx.get()


def _resolve_request_id(headers: list[tuple[bytes, bytes]]) -> str:
    for key, value in headers:
        if key == _REQUEST_ID_HEADER_BYTES:
            candidate = value.decode("latin-1")
            if _VALID_REQUEST_ID.fullmatch(candidate):
                return candidate
            break
    return uuid.uuid4().hex


class RequestContextMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return

        request_id = _resolve_request_id(scope.get("headers", []))
        scope.setdefault("state", {})["request_id"] = request_id
        token = _request_id_ctx.set(request_id)

        async def send_with_request_id(message: Message) -> None:
            if message["type"] == "http.response.start":
                MutableHeaders(scope=message)[REQUEST_ID_HEADER] = request_id
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            _request_id_ctx.reset(token)
