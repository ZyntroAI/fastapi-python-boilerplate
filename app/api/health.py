import asyncio

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

router = APIRouter(tags=["health"])


@router.get("/healthz", include_in_schema=False)
async def liveness() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz", include_in_schema=False)
async def readiness(request: Request) -> JSONResponse:
    async def _db() -> None:
        async with request.app.state.engine.connect() as conn:
            await conn.execute(text("SELECT 1"))

    async def _redis() -> None:
        if request.app.state.redis is not None:
            await request.app.state.redis.ping()

    checks: dict[str, str] = {}
    for name, probe in (("database", _db), ("redis", _redis)):
        try:
            async with asyncio.timeout(2):
                await probe()
            checks[name] = "ok"
        except Exception:
            checks[name] = "fail"  # no error detail leaks to the probe response

    healthy = all(v == "ok" for v in checks.values())
    return JSONResponse({"checks": checks}, status_code=200 if healthy else 503)