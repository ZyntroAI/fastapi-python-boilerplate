from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import text

from app.api.deps import get_redis, get_session_factory

router = APIRouter(tags=["health"])


@router.get("/health")
async def liveness() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready")
async def readiness(request: Request) -> dict[str, str]:
    checks: dict[str, str] = {}

    # Check DB
    try:
        session_factory = get_session_factory(request)
        async with session_factory() as session:
            await asyncio.wait_for(session.execute(text("SELECT 1")), timeout=2.0)
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "error"

    # Check Redis (optional in debug)
    redis = get_redis(request)
    if redis is None:
        checks["redis"] = "not_configured"
    else:
        try:
            await asyncio.wait_for(redis.ping(), timeout=2.0)
            checks["redis"] = "ok"
        except Exception:
            checks["redis"] = "error"

    if checks["database"] != "ok" or checks["redis"] == "error":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=checks,
        )
    return {"status": "ready", **checks}
