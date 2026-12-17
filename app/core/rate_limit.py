from fastapi import Request, HTTPException, status

from app.core.cache import redis_client


async def rate_limit(request: Request, limit: int = 10, window_seconds: int = 60):
    """
    Simple fixed‑window rate limiter.
    limit = maximum requests per window_seconds
    """
    client_ip = request.client.host
    key = f"rate_limit:{client_ip}"

    current = redis_client.get(key)
    if current is None:
        redis_client.setex(key, window_seconds, 1)
    else:
        count = int(current)
        if count >= limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please try again later."
            )
        redis_client.incr(key)
