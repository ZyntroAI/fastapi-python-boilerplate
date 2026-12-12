from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import logging
from typing import Any

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.config import AppSettings, get_settings

logger = logging.getLogger(__name__)


def _to_async_database_url(database_url: str) -> str:
    """Normalize synchronous psycopg DSNs to asyncpg for SQLAlchemy AsyncEngine when needed."""
    if database_url.startswith("postgresql+psycopg://"):
        return database_url.replace("postgresql+psycopg://", "postgresql+asyncpg://", 1)
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return database_url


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
    """Validate settings, create async DB engine/sessionmaker, and configure telemetry."""
    # 1. Validate AppSettings early (enforces ENV=production guards & lease invariants)
    settings = get_settings()
    logging.basicConfig(level=getattr(logging, settings.log_level))
    logger.info(
        "Starting runtime (env=%s, worker_id=%s)",
        settings.env,
        settings.worker_id,
    )

    # 2. Initialize async SQLAlchemy engine and session factory
    async_url = _to_async_database_url(settings.database_url)
    engine_kwargs: dict[str, Any] = {"pool_pre_ping": True}
    if not async_url.startswith("sqlite"):
        engine_kwargs["pool_size"] = max(5, settings.worker_concurrency)
        engine_kwargs["max_overflow"] = 10

    engine: AsyncEngine = create_async_engine(async_url, **engine_kwargs)
    session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
    )

    # 3. Configure telemetry hooks
    _setup_telemetry(settings, app)

    app.state.settings = settings
    app.state.db_engine = engine
    app.state.session_factory = session_factory

    try:
        yield
    finally:
        logger.info("Shutting down runtime and disposing database engine")
        await engine.dispose()


def create_app() -> FastAPI:
    application = FastAPI(
        title="ZyntroAI Manus Runtime",
        lifespan=app_lifespan,
    )

    @application.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "env": application.state.settings.env}

    return application
