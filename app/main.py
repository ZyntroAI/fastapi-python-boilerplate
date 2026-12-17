# app/main.py — the only place where the application is assembled
from __future__ import annotations
from datetime import datetime
from fastapi.security import HTTPBearer
from fastapi import FastAPI

from app.lifespan import lifespan

app = FastAPI(lifespan=lifespan)

import asyncio
import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api.v1.api import api_router
from app.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.lifespan import app_lifespan
from app.middleware.cors import setup_cors

logger = logging.getLogger(__name__)


def _register_health_routes(app: FastAPI) -> None:
    @app.get("/healthz", tags=["health"])
    async def liveness() -> dict[str, str]:
        return {"status": "ok"}  # process-only, no I/O

    @app.get("/readyz", tags=["health"])
    async def readiness(request: Request) -> JSONResponse:
        try:
            async with asyncio.timeout(2.0):
                async with request.app.state.db_engine.connect() as conn:
                    await conn.execute(text("SELECT 1"))
        except Exception:
            logger.warning("Readiness check failed", exc_info=True)
            return JSONResponse({"status": "unavailable"}, status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
        return JSONResponse({"status": "ready"})


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="ZyntroAI Manus Runtime",
        version="1.0.0",
        lifespan=app_lifespan,
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None if settings.is_production else "/redoc",
        openapi_url=None if settings.is_production else "/openapi.json",
    )
    setup_cors(app, settings)
    register_exception_handlers(app)
    _register_health_routes(app)
    app.include_router(api_router, prefix="/api/v1")
    return app


app = create_app()
