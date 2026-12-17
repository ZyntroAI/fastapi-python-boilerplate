from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class ProviderSubmitResult:
    def __init__(
        self,
        accepted: bool,
        external_task_id: Optional[str],
        raw_response: Dict[str, Any],
    ):
        self.accepted = accepted
        self.external_task_id = external_task_id
        self.raw_response = raw_response


class BaseProviderAdapter(ABC):
    @abstractmethod
    async def submit_task(
        self,
        *,
        task_id: str,
        prompt: str,
        tools: list[Dict[str, Any]],
        idempotency_key: str,
    ) -> ProviderSubmitResult:
        pass

    @abstractmethod
    async def poll_task_status(
        self,
        *,
        external_task_id: str,
    ) -> Dict[str, Any]:
        pass
