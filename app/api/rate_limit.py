from collections.abc import Callable

from fastapi import HTTPException, Request, status

from app.config import get_settings


def client_ip(request: Request) -> str:
    """Resolve the client IP. Honors X-Forwarded-For only from trusted proxies, right to left."""
    peer = request.client.host if request.client else "unknown"
    trusted = get_settings().trusted_proxy_set
    if peer not in trusted:
        return peer
    hops = [h.strip() for h in request.headers.get("x-forwarded-for", "").split(",") if h.strip()]
    for hop in reversed(hops):
        if hop not in trusted:
            return hop
    return peer


def rate_limit_by_ip(scope: str, *, limit: int, window: int) -> Callable:
    async def _dependency(request: Request) -> None:
        redis = request.app.state.redis
        if redis is None:  # only reachable in local dev; prod requires REDIS_URL
            return
        key = f"rl:{scope}:{client_ip(request)}"
        async with redis.pipeline(transaction=True) as pipe:
            pipe.incr(key)
            pipe.expire(key, window, nx=True)
            count, _ = await pipe.execute()
        if count > limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests",
                headers={"Retry-After": str(window)},
            )

    return _dependency
