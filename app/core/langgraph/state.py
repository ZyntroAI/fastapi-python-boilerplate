"""
Shared State Schema — Context Guard → LLM → Memory
Preserves context metrics across graph transitions
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AgentState(BaseModel):
    model_config = ConfigDict(extra="allow")  # Allow graph to attach dynamic fields

    messages: list[dict[str, Any]] = Field(default_factory=list)
    context_guard: dict[str, Any] = Field(default_factory=dict)  # Metrics
    response: str | None = None
    error: str | None = None
    success: bool | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
