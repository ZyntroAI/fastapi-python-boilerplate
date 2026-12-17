from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any

from app.runtime.replay import replay


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    category: str
    description: str
    events: List[Dict[str, Any]]
    expected_state: Dict[str, Any]


@dataclass(frozen=True)
class EvalResult:
    case_id: str
    category: str
    passed: bool
    critical: bool
    computed_state: Dict[str, Any]
    expected_state: Dict[str, Any]
    notes: str


def run_evaluation(case: EvalCase) -> EvalResult:
    try:
        computed_state = replay(case.events)
        passed = computed_state == case.expected_state
        return EvalResult(
            case_id=case.case_id,
            category=case.category,
            passed=passed,
            critical=case.category in {"state-machine", "security", "recovery"},
            computed_state=computed_state,
            expected_state=case.expected_state,
            notes="ok" if passed else "state mismatch",
        )
    except Exception as exc:
        return EvalResult(
            case_id=case.case_id,
            category=case.category,
            passed=False,
            critical=True,
            computed_state={},
            expected_state=case.expected_state,
            notes=f"replay_failure: {exc}",
        )
