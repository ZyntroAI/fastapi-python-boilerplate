from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class AnonymizedPlatformMetric:
    metric_id: str
    metric_type: str
    value: float
    count: int
    recorded_at: str
