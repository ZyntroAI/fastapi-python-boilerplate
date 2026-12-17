from contextlib import AsyncExitStack, asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from redis.asyncio import Redis

from app.claude_client import ClaudeClient
from app.config import get_settings
from app.db.session import build_engine, build_sessionmaker


@asynccontextmanager
async def app_lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    async with AsyncExitStack() as stack:
        engine = build_engine(settings)
        stack.push_async_callback(engine.dispose)
        app.state.settings = settings
        app.state.db_engine = engine
        app.state.session_factory = build_sessionmaker(engine)

        redis = Redis.from_url(settings.redis_url, decode_responses=True, socket_timeout=2.0) if settings.redis_url else None
        app.state.redis = redis  # read by rate_limit_by_ip; None only in local dev
        if redis is not None:
            stack.push_async_callback(redis.aclose)

        key = settings.anthropic_api_key.get_secret_value() if settings.anthropic_api_key else None
        claude = ClaudeClient(api_key=key, timeout=settings.anthropic_timeout_seconds)
        stack.push_async_callback(claude.aclose)
        app.state.claude = claude
        yield
