"""Simple per-IP sliding-window rate limiter (in-memory).

Env:
    RATE_LIMIT_PER_MINUTE   requests allowed per IP per window (default 60)

Note: this store lives in worker memory, so each uvicorn worker gets its own
counter. For multi-worker / production deployments, back this with Redis
(e.g. the `limits` library or slowapi) instead of this implementation.
"""

import os
import time
from collections import defaultdict, deque

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, per_minute: int | None = None, window_seconds: int = 60):
        super().__init__(app)
        self.per_minute = (
            per_minute if per_minute is not None else int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
        )
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    @staticmethod
    def _client_key(request: Request) -> str:
        forwarded = request.headers.get("X-Forwarded-For", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "anon"

    async def dispatch(self, request: Request, call_next):
        key = self._client_key(request)
        now = time.monotonic()
        hits = self._hits[key]

        while hits and now - hits[0] > self.window:
            hits.popleft()

        if len(hits) >= self.per_minute:
            retry_after = max(1, int(self.window - (now - hits[0])) + 1)
            return JSONResponse(
                status_code=429,
                content={
                    "error": {
                        "code": "rate_limited",
                        "message": "Too many requests, please slow down.",
                    }
                },
                headers={"Retry-After": str(retry_after)},
            )

        hits.append(now)
        return await call_next(request)
