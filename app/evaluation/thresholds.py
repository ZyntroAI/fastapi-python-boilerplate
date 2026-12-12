from __future__ import annotations
import yaml
from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class GateThresholds:
    minimum_pass_rate: float
    minimum_required_case_pass_rate: float
    maximum_critical_failures: int
    require_replay_determinism: bool
    require_no_secret_leaks: bool
    require_no_unresolved_critical_findings: bool


@dataclass(frozen=True)
class CategoryThresholds:
    state_machine: float
    security: float
    recovery: float
    provider_integration: float


def load_thresholds(path: str = "evals/thresholds.yaml") -> tuple[GateThresholds, CategoryThresholds]:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    gates = GateThresholds(
        minimum_pass_rate=float(data["gates"]["minimum_pass_rate"]),
        minimum_required_case_pass_rate=float(data["gates"]["minimum_required_case_pass_rate"]),
        maximum_critical_failures=int(data["gates"]["maximum_critical_failures"]),
        require_replay_determinism=bool(data["gates"]["require_replay_determinism"]),
        require_no_secret_leaks=bool(data["gates"]["require_no_secret_leaks"]),
        require_no_unresolved_critical_findings=bool(data["gates"]["require_no_unresolved_critical_findings"]),
    )

    categories = CategoryThresholds(
        state_machine=float(data["categories"]["state-machine"]["minimum_pass_rate"]),
        security=float(data["categories"]["security"]["minimum_pass_rate"]),
        recovery=float(data["categories"]["recovery"]["minimum_pass_rate"]),
        provider_integration=float(data["categories"]["provider-integration"]["minimum_pass_rate"]),
    )

    return gates, categories
