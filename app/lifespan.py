from __future__ import annotations

import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.db.session import build_engine, build_sessionmaker
from app.hooks.registry import register_default_hooks, registry
from app.integrations.slack import SlackIntegration
from app.integrations.webhook_client import WebhookIntegration

logger = logging.getLogger(__name__)


def _build_slack_integration(settings: object) -> SlackIntegration:
    return SlackIntegration(
        webhook_url=getattr(settings, "slack_webhook_url", None),
        bot_token=getattr(settings, "slack_bot_token", None),
        default_channel=getattr(settings, "slack_default_channel", None),
    )


def _build_webhook_integration(settings: object) -> WebhookIntegration:
    return WebhookIntegration(
        signing_secret=getattr(settings, "webhook_signing_secret", None),
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    engine = build_engine(settings)
    session_factory = build_sessionmaker(engine)
    hook_registry = register_default_hooks(registry)
    slack_integration = _build_slack_integration(settings)
    webhook_integration = _build_webhook_integration(settings)

    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.hook_registry = hook_registry
    app.state.slack_integration = slack_integration
    app.state.webhook_integration = webhook_integration

    try:
        yield
    finally:
        results = await asyncio.gather(
            slack_integration.aclose(),
            webhook_integration.aclose(),
            engine.dispose(),
            return_exceptions=True,
        )
        for item in results:
            if isinstance(item, BaseException):
                logger.warning(
                    "Error during application shutdown cleanup",
                    extra={"error": str(item)},
                    exc_info=True,
                )
