# app/api/rate_limit.py
from __future__ import annotations

import ipaddress
import logging
import re
from collections.abc import Awaitable, Callable
from typing import Final

from fastapi import HTTPException, Request, status
from redis.exceptions import RedisError

from app.config import get_settings

logger = logging.getLogger(__name__)

_SCOPE_PATTERN: Final[re.Pattern[str]] = re.compile(r"[a-z][a-z0-9_]{0,63}")
_KEY_PREFIX: Final[str] = "rl"
_UNKNOWN_PEER: Final[str] = "unknown"


def client_ip(request: Request) -> str:
    """คืน IP ของ client จริง

    X-Forwarded-For ใช้เฉพาะเมื่อ peer อยู่ใน trusted_proxy_set
    เลือกค่าทางขวาสุดที่ไม่ใช่ proxy ที่เชื่อถือได้ เพราะ proxy ที่เชื่อถือได้เป็นผู้เติมค่านั้นเอง
    """
    peer = request.client.host if request.client else _UNKNOWN_PEER
    trusted = get_settings().trusted_proxy_set
    if peer not in trusted:
        return peer

    forwarded = request.headers.get("x-forwarded-for", "")
    for part in reversed(forwarded.split(",")):
        candidate = part.strip()
        if not candidate or candidate in trusted:
            continue
        try:
            ipaddress.ip_address(candidate)
        except ValueError:
            # ค่าที่ไม่ใช่ IP บ่งชี้ว่า header ผิดปกติ จึงไม่เชื่อค่าใดใน header นี้
            return peer
        return candidate
    return peer


def _handle_unavailable(
    scope: str,
    *,
    fail_open: bool,
    reason: str,
    exc: BaseException | None = None,
) -> None:
    if fail_open:
        logger.warning(
            "rate_limit_fail_open",
            extra={"scope": scope, "reason": reason},
            exc_info=exc,
        )
        return
    logger.warning(
        "rate_limit_fail_closed",
        extra={"scope": scope, "reason": reason},
        exc_info=exc,
    )
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Rate limiter unavailable",
    )


def rate_limit_by_ip(
    scope: str,
    *,
    limit: int,
    window: int,
    fail_open: bool = False,
) -> Callable[[Request], Awaitable[None]]:
    """FastAPI dependency จำกัดคำขอต่อ IP ต่อหน้าต่างเวลาแบบ fixed window

    ต้องการ Redis >= 7.0 เพราะใช้ EXPIRE ... NX
    fail_open=False (ค่าเริ่มต้น): Redis ใช้ไม่ได้ -> ตอบ 503 เหมาะกับ auth และ endpoint ที่ต้องกัน brute force
    fail_open=True: Redis ใช้ไม่ได้ -> อนุญาตคำขอและบันทึก log เหมาะกับ endpoint ที่ availability สำคัญกว่า
    """
    if not _SCOPE_PATTERN.fullmatch(scope):
        raise ValueError(f"invalid rate limit scope: {scope!r}")
    if limit < 1 or window < 1:
        raise ValueError("limit and window must be >= 1")

    async def _dependency(request: Request) -> None:
        redis = getattr(request.app.state, "redis", None)
        if redis is None:
            if get_settings().debug:
                return
            _handle_unavailable(scope, fail_open=fail_open, reason="redis_not_configured")
            return

        key = f"{_KEY_PREFIX}:{scope}:{client_ip(request)}"
        try:
            async with redis.pipeline(transaction=True) as pipe:
                pipe.incr(key)
                pipe.expire(key, window, nx=True)
                pipe.ttl(key)
                raw_count, _, raw_ttl = await pipe.execute()
        except RedisError as exc:
            _handle_unavailable(
                scope,
                fail_open=fail_open,
                reason="redis_error",
                exc=exc,
            )
            return

        if int(raw_count) <= limit:
            return

        ttl = int(raw_ttl)
        retry_after = ttl if ttl > 0 else window
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests",
            headers={"Retry-After": str(retry_after)},
        )

    return _dependency
