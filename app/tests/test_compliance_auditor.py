
## 📄 `tests/test_compliance_auditor.py`
```python
from app.compliance_auditor.regulatory_rule import RegulatoryRule
from app.compliance_auditor.compliance_checker import ComplianceChecker


def test_basic_compliance_check():
    rule = RegulatoryRule(
        rule_id="gdpr‑retention‑01",
        framework="GDPR",
        description="personal data must not be retained longer than permitted",
    )
    checker = ComplianceChecker()
    finding = checker.check(rule)
    assert finding.compliant
