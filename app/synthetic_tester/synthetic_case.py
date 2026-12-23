from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class SyntheticTestCase:
    case_id: str
    category: str  # realistic, edge_case, adversarial
    generated_payload: Dict[str, Any]
