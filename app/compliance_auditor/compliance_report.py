from __future__ import annotations
from dataclasses import dataclass
from typing import List
from app.compliance_auditor.compliance_checker import ComplianceFinding


@dataclass(frozen=True)
class ComplianceReport:
    report_id: str
    tenant_id: str
    framework: str
    findings: List[ComplianceFinding]
