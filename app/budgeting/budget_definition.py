from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class Budget:
    tenant_id: str
    monthly_hard_limit_usd: float
    monthly_soft_limit_usd: float
    per_task_max_usd: float
@dataclass(frozen=True)
class SpendRecord:
tenant_id: str
task_id: str
cost_usd: float
recorded_at: str
