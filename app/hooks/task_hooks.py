from __future__ import annotations

import logging
from typing import Any

from app.hooks.base import BaseHook

logger = logging.getLogger(__name__)


class TaskCreatedHook(BaseHook):
    name = "task-created"

    async def execute(self, payload: dict[str, Any]) -> None:
        task_id = payload.get("id") or payload.get("task_id")
        title = payload.get("title")
        tenant_id = payload.get("tenant_id")

        logger.info(
            "Task created hook executed",
            extra={
                "hook_name": self.name,
                "task_id": task_id,
                "title": title,
                "tenant_id": tenant_id,
                "payload_keys": sorted(payload.keys()),
            },
        )
