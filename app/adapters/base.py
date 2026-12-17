# app/adapters/base.py
from dataclasses import dataclass
from typing import Any, Protocol

@dataclass
class ToolExecution:
    data: dict[str, Any]

@dataclass
class ToolFailure(Exception):
    code: str
    retryable: bool = False
    outcome_unknown: bool = False

class ToolAdapter(Protocol):
    async def execute(
        self,
        arguments: dict[str, Any],
        idempotency_key: str,
    ) -> ToolExecution:
        ...

    async def reconcile(
        self,
        idempotency_key: str,
        input_hash: str,
    ) -> str:  # "succeeded" | "not_found" | "unknown"
        ...
