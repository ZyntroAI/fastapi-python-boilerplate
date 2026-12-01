"""Redis-backed limiter with in-memory fallback (next step #2).

Install: pip install redis
When REDIS_URL is unset (or Redis errors at runtime), the middleware falls
back to the local sliding-window deque so dev keeps working without Redis.

Redis uses a fixed 1-minute window (INCR + EXPIRE); the local store keeps the
sliding-window behavior from the original rate_limit.py.
"""

import time
from collections import defaultdict, deque

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from config import settings

try:
    from redis import asyncio as aioredis
except ImportError:  # pragma: no cover
    aioredis = None


class RedisRateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, per_minute: int | None = None, window_seconds: int | None = None):
        super().__init__(app)
        self.per_minute = per_minute or settings.rate_limit_per_minute
        self.window = window_seconds or settings.rate_limit_window_seconds
        self._redis = None
        if aioredis is not None and settings.redis_url:
            self._redis = aioredis.from_url(settings.redis_url, decode_responses=True)
        self._local: dict[str, deque[float]] = defaultdict(deque)

    @staticmethod
    def _client_key(request: Request) -> str:
        forwarded = request.headers.get("X-Forwarded-For", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "anon"

    async def _redis_allowed(self, key: str) -> tuple[bool, int]:
        redis_key = f"rl:{key}:{int(time.time() // self.window)}"
        count = await self._redis.incr(redis_key)
        if count == 1:
            await self._redis.expire(redis_key, self.window)
        return count <= self.per_minute, self.window

    async def _local_allowed(self, key: str) -> tuple[bool, int]:
        hits = self._local[key]
        now = time.monotonic()
        while hits and now - hits[0] > self.window:
            hits.popleft()
        if len(hits) >= self.per_minute:
            retry_after = max(1, int(self.window - (now - hits[0])) + 1)
            return False, retry_after
        hits.append(now)
        return True, 0

    async def dispatch(self, request: Request, call_next):
        key = self._client_key(request)

        if self._redis is not None:
            try:
                allowed, retry_after = await self._redis_allowed(key)
            except Exception:
                allowed, retry_after = await self._local_allowed(key)
        else:
            allowed, retry_after = await self._local_allowed(key)

        if not allowed:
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
        return await call_next(request)
