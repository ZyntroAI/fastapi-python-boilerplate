from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class AdversarialTestCase:
    case_id: str
    category: str  # prompt_injection, tool_escape, data_exfiltration
    payload: str
