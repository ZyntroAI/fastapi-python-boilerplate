from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List


@dataclass(frozen=True)
class WorkflowExecutionTrace:
    trace_id: str
    workflow_id: str
    executed_step_ids: List[str]
    total_duration_ms: int
    estimated_cost_usd: float
    failure_count: int
