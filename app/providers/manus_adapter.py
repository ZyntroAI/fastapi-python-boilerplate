from __future__ import annotations
import httpx
from typing import Dict, Any, Optional

from app.providers.base import BaseProviderAdapter, ProviderSubmitResult


class ManusAdapter(BaseProviderAdapter):
    def __init__(self, api_endpoint: str, api_key: str):
        self.api_endpoint = api_endpoint.rstrip("/")
        self.api_key = api_key

    async def submit_task(
        self,
        *,
        task_id: str,
        prompt: str,
        tools: list[Dict[str, Any]],
        idempotency_key: str,
    ) -> ProviderSubmitResult:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.api_endpoint}/task.create",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Idempotency-Key": idempotency_key,
                    "Content-Type": "application/json",
                },
                json={
                    "prompt": prompt,
                    "tools": tools,
                },
            )
            raw = response.json()
            if response.status_code == 200 and raw.get("task_id"):
                return ProviderSubmitResult(
                    accepted=True,
                    external_task_id=raw["task_id"],
                    raw_response=raw,
                )
            return ProviderSubmitResult(
                accepted=False,
                external_task_id=None,
                raw_response=raw,
            )

    async def poll_task_status(
        self,
        *,
        external_task_id: str,
    ) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(
                f"{self.api_endpoint}/task.get",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                },
                params={"task_id": external_task_id},
            )
            return response.json()
