from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class RegulatoryRule:
    rule_id: str
    framework: str # GDPR, HIPAA, etc.
    description: str
