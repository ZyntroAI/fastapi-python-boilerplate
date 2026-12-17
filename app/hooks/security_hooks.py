from __future__ import annotations

import logging
from typing import Any

from app.hooks.base import BaseHook
from app.integrations.slack import SlackIntegration
from app.integrations.webhook_client import WebhookIntegration

logger = logging.getLogger(__name__)


class SecurityAlertHook(BaseHook):
    """Handles security events, logs safe audit metadata, and dispatches alerts."""

    name = "security-alert"
    fail_open = False

    async def execute(self, payload: dict[str, Any]) -> None:
        tenant_id_raw = payload.get("tenant_id")
        tenant_id = str(tenant_id_raw) if tenant_id_raw is not None else None
        severity = str(payload.get("severity", "medium")).lower()
        event_type = str(payload.get("event_type") or payload.get("event") or "security_event")
        actor_id = payload.get("actor_id") or payload.get("user_id")
        message = str(
            payload.get("message")
            or f"[{severity.upper()}] Security event '{event_type}' detected"
        )

        log_fn = logger.error if severity in {"high", "critical"} else logger.warning
        log_fn(
            "Security alert triggered",
            extra={
                "hook_name": self.name,
                "tenant_id": tenant_id,
                "severity": severity,
                "event_type": event_type,
                "actor_id": actor_id,
                "payload_keys": sorted(payload.keys()),
            },
        )

        should_dispatch = bool(payload.get("notify", severity in {"high", "critical"}))
        if not should_dispatch:
            return

        slack: SlackIntegration | None = payload.get("slack_integration")
        if slack is not None and slack.is_configured:
            await slack.send_message(
                f"*Security Alert* (`{severity}`) — `{event_type}`\n"
                f"Tenant: `{tenant_id or 'unknown'}` | Actor: `{actor_id or 'unknown'}`\n"
                f"{message}",
                channel=payload.get("slack_channel"),
                tenant_id=tenant_id,
            )

        webhook: WebhookIntegration | None = payload.get("webhook_integration")
        webhook_url: str | None = payload.get("webhook_url")
        if webhook is not None and webhook_url:
            safe_payload = {
                "event_type": event_type,
                "severity": severity,
                "actor_id": actor_id,
                "message": message,
            }
            await webhook.send_event(
                webhook_url,
                event=f"security.{severity}",
                payload=safe_payload,
                tenant_id=tenant_id,
            )
