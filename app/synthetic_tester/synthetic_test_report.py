from __future__ import annotations
from dataclasses import dataclass
from typing import List
from app.synthetic_tester.synthetic_case import SyntheticTestCase


@dataclass(frozen=True)
class SyntheticTestReport:
    report_id: str
    total_generated: int
    realistic_passed: int
    edge_case_passed: int
    adversarial_blocked: int
