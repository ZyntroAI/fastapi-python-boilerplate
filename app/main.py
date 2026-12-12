# app/main.py
from contextlib import asynccontextmanager

from anthropic import AsyncAnthropic
from fastapi import FastAPI
from redis.asyncio import Redis

from app.config import get_settings
from app.db.session import build_engine, build_sessionmaker

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = build_engine(settings.DATABASE_URL)
    app.state.engine = engine
    app.state.db_sessionmaker = build_sessionmaker(engine)
    app.state.redis = (
        Redis.from_url(settings.REDIS_URL, socket_timeout=2) if settings.REDIS_URL else None
    )
    app.state.anthropic = (
        AsyncAnthropic(
            api_key=settings.ANTHROPIC_API_KEY.get_secret_value(),
            timeout=settings.ANTHROPIC_TIMEOUT_SECONDS,
            max_retries=3,
        )
        if settings.ANTHROPIC_API_KEY else None
    )
    try:
        yield
    finally:
        if app.state.anthropic is not None:
            await app.state.anthropic.close()
        if app.state.redis is not None:
            await app.state.redis.aclose()
        await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    lifespan=lifespan,
    docs_url=None if settings.ENVIRONMENT == "production" else "/docs",
)
