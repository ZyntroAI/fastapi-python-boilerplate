from __future__ import annotations
from dataclasses import dataclass
from typing import List
from app.observatory.anonymized_metric import AnonymizedPlatformMetric


@dataclass(frozen=True)
class PlatformHealthReport:
    report_id: str
    period_start: str
    period_end: str
    top_failure_modes: List[str]
    average_semantic_quality: float
    provider_reliability_ranking: List[str]


class HealthReporter:
    def generate(self, metrics: List[AnonymizedPlatformMetric]) -> PlatformHealthReport:
        return PlatformHealthReport(
            report_id="report‑001",
            period_start="2026‑12‑01",
            period_end="2026‑12‑21",
            top_failure_modes=["permission_gap", "provider_timeout", "schema_error"],
            average_semantic_quality=0.84,
            provider_reliability_ranking=["manus", "local‑agent", "fallback‑llm"],
        )
