from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class WorkerPoolMetrics:
    pending_queue_depth: int
    active_workers: int
    cpu_utilization_pct: float
    memory_utilization_pct: float
    high_priority_pending: int
