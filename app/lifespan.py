from __future__ import annotations

import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

from app.config import AppSettings, get_settings
from app.services.claude_client import ClaudeClient

logger = logging.getLogger(__name__)


def _to_async_database_url(database_url: str) -> str:
    """Normalize synchronous psycopg DSNs to asyncpg for SQLAlchemy AsyncEngine when needed."""
    if database_url.startswith("postgresql+psycopg://"):
        return database_url.replace("postgresql+psycopg://", "postgresql+asyncpg://", 1)
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return database_url


def _build_engine(settings: AppSettings) -> AsyncEngine:
    async_url = _to_async_database_url(settings.database_url)
    if async_url.startswith("sqlite"):
        return create_async_engine(async_url, pool_pre_ping=True)

    # Pool sizes are explicit settings. Size them against Postgres max_connections:
    # total = (db_pool_size + db_max_overflow) * uvicorn_workers * pods
    return create_async_engine(
        async_url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_timeout=settings.db_pool_timeout,
        pool_recycle=settings.db_pool_recycle,
        pool_pre_ping=settings.db_pool_pre_ping,
    )


def _setup_telemetry(settings: AppSettings, app: FastAPI) -> None:
    """Initialize Prometheus/OTLP hooks if available without breaking startup when optional."""
    if settings.otlp_endpoint:
        try:
            from app.observability.metrics import setup_otlp  # type: ignore[attr-defined]

            setup_otlp(endpoint=settings.otlp_endpoint, app=app)
            logger.info("OTLP telemetry configured for endpoint=%s", settings.otlp_endpoint)
        except ImportError:
            logger.warning(
                "OTLP_ENDPOINT is set (%s) but optional 'otel' extra / setup_otlp is unavailable",
                settings.otlp_endpoint,
            )


@asynccontextmanager
async def app_lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Validate settings, create shared resources, and tear them down in reverse order."""
    settings = get_settings()
    logging.basicConfig(level=getattr(logging, settings.log_level))
    logger.info("Starting runtime (env=%s, worker_id=%s)", settings.env, settings.worker_id)

    # Each resource registers its cleanup right after creation, so a failure partway
    # through startup still releases everything created so far. Callbacks run LIFO.
    async with AsyncExitStack() as stack:
        _setup_telemetry(settings, app)

        engine = _build_engine(settings)
        stack.push_async_callback(engine.dispose)
        app.state.settings = settings
        app.state.db_engine = engine
        app.state.session_factory = async_sessionmaker(bind=engine, expire_on_commit=False)

        claude = ClaudeClient(api_key=settings.anthropic_api_key)
        stack.push_async_callback(claude.aclose)
        app.state.claude = claude

        yield

    logger.info("Runtime shut down cleanly")


def create_app() -> FastAPI:
    application = FastAPI(title="ZyntroAI Manus Runtime", lifespan=app_lifespan)

    @application.get("/healthz")
    @application.get("/health", include_in_schema=False)  # legacy alias; remove after probes move
    async def liveness() -> dict[str, str]:
        # Process-only check with no I/O, so frequent probes cost nothing.
        return {"status": "ok"}

    @application.get("/readyz")
    async def readiness() -> JSONResponse:
        # Bounded DB check. A pod whose database is unreachable is removed from the
        # Service instead of receiving traffic it can't serve.
        try:
            async with application.state.db_engine.connect() as conn:
                await asyncio.wait_for(conn.execute(text("SELECT 1")), timeout=2.0)
        except Exception:
            logger.warning("Readiness check failed", exc_info=True)
            return JSONResponse({"status": "unavailable"}, status_code=503)
        return JSONResponse({"status": "ready"})

    return application
