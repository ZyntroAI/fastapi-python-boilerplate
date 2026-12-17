from __future__ import annotations

import logging
from typing import Any

from app.hooks.base import BaseHook

logger = logging.getLogger(__name__)


class SecurityAlertHook(BaseHook):
    name = "security-alert"

    async def execute(self, payload: dict[str, Any]) -> None:
        tenant_id = payload.get("tenant_id")
        severity = str(payload.get("severity", "medium")).lower()
        event_type = payload.get("event_type") or payload.get("event")
        actor_id = payload.get("actor_id") or payload.get("user_id")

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
