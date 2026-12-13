from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderProfile:
    provider_name: str
    task_type: str
    success_rate: float
    semantic_quality_avg: float
    avg_latency_ms: float
    estimated_cost_per_task_usd: float
