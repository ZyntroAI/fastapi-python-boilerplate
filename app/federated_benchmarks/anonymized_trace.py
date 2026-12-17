from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class AnonymizedBenchmarkTrace:
    trace_id: str
    task_type: str
    anonymized_journal: Dict[str, Any]
    expected_behavior: Dict[str, Any]
