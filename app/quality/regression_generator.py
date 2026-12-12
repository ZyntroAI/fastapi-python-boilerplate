from __future__ import annotations
import uuid
from dataclasses import dataclass
from typing import Dict, Any, List


@dataclass(frozen=True)
class RegressionTestCase:
    case_id: str
    tenant_id: str
    agent_family: str
    provider: str
    events: List[Dict[str, Any]]
    expected_final_state: Dict[str, Any]


def generate_regression_case(
    journal: Dict[str, Any],
    final_state: Dict[str, Any],
) -> RegressionTestCase:
    return RegressionTestCase(
        case_id=f"auto-{str(uuid.uuid4())[:12]}",
        tenant_id=journal["tenant_id"],
        agent_family=journal["agent_family"],
        provider=journal["provider"],
        events=journal["events"],
        expected_final_state=final_state,
    )
