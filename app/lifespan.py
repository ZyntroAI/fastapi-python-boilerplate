from __future__ import annotations

import asyncio
import logging
from collections.abc import AsyncIterator, Awaitable
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from redis.asyncio import Redis
from redis.asyncio import from_url as redis_from_url

from app.config import Settings, get_settings
from app.db.session import build_engine, build_sessionmaker
from app.hooks.registry import register_default_hooks, registry
from app.integrations.slack import SlackIntegration
from app.integrations.webhook_client import WebhookIntegration
from app.services.claude_client import ClaudeClient

logger = logging.getLogger(__name__)


def _build_slack_integration(settings: Settings) -> SlackIntegration:
    return SlackIntegration(
        webhook_url=settings.slack_webhook_url,
        bot_token=settings.slack_bot_token,
        default_channel=settings.slack_default_channel,
    )


def _build_webhook_integration(settings: Settings) -> WebhookIntegration:
    return WebhookIntegration(
        signing_secret=settings.webhook_signing_secret,
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    if not settings.debug and not settings.redis_url:
        raise RuntimeError("REDIS_URL is required when debug=False")

    engine = None
    slack_integration: SlackIntegration | None = None
    webhook_integration: WebhookIntegration | None = None
    redis_client: Redis | None = None
    http_client: httpx.AsyncClient | None = None
    anthropic_client: ClaudeClient | None = None

    try:
        engine = build_engine(settings)
        session_factory = build_sessionmaker(engine)
        hook_registry = register_default_hooks(registry)
        slack_integration = _build_slack_integration(settings)
        webhook_integration = _build_webhook_integration(settings)

        redis_client = (
            redis_from_url(settings.redis_url, decode_responses=True)
            if settings.redis_url
            else None
        )
        http_client = httpx.AsyncClient(
            timeout=httpx.Timeout(connect=5.0, read=30.0, write=10.0, pool=5.0),
            limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
        )

        api_key = (settings.anthropic_api_key or "").strip()
        anthropic_client = ClaudeClient(api_key=api_key) if api_key else None

        app.state.settings = settings
        app.state.engine = engine
        app.state.session_factory = session_factory
        app.state.hook_registry = hook_registry
        app.state.slack_integration = slack_integration
        app.state.webhook_integration = webhook_integration
        app.state.redis = redis_client
        app.state.http = http_client
        app.state.anthropic = anthropic_client

        yield
    finally:
        close_tasks: list[Awaitable[object]] = []
        if slack_integration is not None:
            close_tasks.append(slack_integration.aclose())
        if webhook_integration is not None:
            close_tasks.append(webhook_integration.aclose())
        if anthropic_client is not None:
            close_tasks.append(anthropic_client.aclose())
        if http_client is not None:
            close_tasks.append(http_client.aclose())
        if redis_client is not None:
            close_tasks.append(redis_client.aclose())
        if engine is not None:
            close_tasks.append(engine.dispose())

        if close_tasks:
            results = await asyncio.gather(*close_tasks, return_exceptions=True)
            for item in results:
                if isinstance(item, BaseException):
                    logger.warning(
                        "Error during application shutdown cleanup",
                        extra={"error": str(item)},
                        exc_info=item,
                    )
