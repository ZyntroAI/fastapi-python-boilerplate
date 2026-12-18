def rate_limit_by_ip(scope: str, *, limit: int, window: int) -> Callable:
    async def _dependency(request: Request) -> None:
        redis = getattr(request.app.state, "redis", None)
        if redis is None:
            if get_settings().debug:
                return
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Rate limiter unavailable",
            )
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
