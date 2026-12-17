"""
Synchronous local execution — NO external dependencies.
Use this to test the ENTIRE execution loop before adding Manus.
"""
from __future__ import annotations
import asyncio
from typing import Dict, Any
from .base import Provider, ProviderRequest, ProviderResult

class LocalProvider(Provider):
    async def submit(self, request: ProviderRequest) -> ProviderResult:
        # Simulate async work
        await asyncio.sleep(0.5)

        query = request.input.get("query", "")

        # Simulate predictable outcomes for testing
        if "fail" in query.lower():
            return ProviderResult(
                provider_task_id=f"local_{request.task_id}",
                status="failed",
                error_code="SIMULATED_FAILURE",
            )

        return ProviderResult(
            provider_task_id=f"local_{request.task_id}",
            status="succeeded",
            output={
                "query": query,
                "result": f"Processed: {query}",
                "processed_by": "local-provider",
            },
        )

    async def get_status(self, provider_task_id: str) -> ProviderResult:
        # Local provider completes immediately in submit()
        return ProviderResult(
            provider_task_id=provider_task_id,
            status="succeeded",
            output={"note": "Local execution is synchronous"},
        )

    async def cancel(self, provider_task_id: str) -> None:
        pass  # Nothing to cancel for local
