from __future__ import annotations

import logging
from typing import Any

from app.hooks.base import BaseHook

logger = logging.getLogger(__name__)


class BackendGenerateHook(BaseHook):
    name = "backend-generate"

    async def execute(self, payload: dict[str, Any]) -> None:
        tenant_id = payload.get("tenant_id")
        task_id = payload.get("task_id")

        logger.info(
            "Executing backend generation hook",
            extra={
                "hook_name": self.name,
                "tenant_id": tenant_id,
                "task_id": task_id,
                "payload_keys": sorted(payload.keys()),
            },
        )
