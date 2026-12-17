from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Request

from app.api.deps import get_slack_integration, get_webhook_integration
from app.integrations.slack import SlackIntegration
from app.integrations.webhook_client import WebhookIntegration

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(
    request: Request,
    slack: SlackIntegration | None = Depends(get_slack_integration),
    webhook: WebhookIntegration | None = Depends(get_webhook_integration),
) -> dict[str, Any]:
    integrations: dict[str, Any] = {}
    if slack is not None:
        integrations["slack"] = await slack.health_check()
    if webhook is not None:
        integrations["webhook"] = await webhook.health_check()

    return {
        "status": "ok",
        "has_engine": hasattr(request.app.state, "engine"),
        "has_hook_registry": hasattr(request.app.state, "hook_registry"),
        "integrations": integrations,
    }
