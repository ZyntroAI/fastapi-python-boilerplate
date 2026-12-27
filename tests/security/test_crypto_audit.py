
import json
import tempfile
import unittest

from pathlib import Path

from scripts.audit_crypto import (
    CryptoAuditError,
    audit_repository,
    build_report,
    validate_policy,
)


class TestCryptoAudit(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        self.policy = {
            "policy_id": "TEST-CWE-327",
            "enabled": True,
            "scan_extensions": [".py"],
            "exclude_directories": [
                "__pycache__",
                "tests",
            ],
            "severity_threshold": "HIGH",
            "fail_on_findings": True,
            "rules": [
                {
                    "id": "CRYPTO-001",
                    "severity": "HIGH",
                    "description": "MD5 usage",
                    "pattern": r"\bhashlib\s*\.\s*md5\s*\(",
                },
                {
                    "id": "CRYPTO-002",
                    "severity": "HIGH",
                    "description": "SHA-1 usage",
                    "pattern": r"\bhashlib\s*\.\s*sha1\s*\(",
                },
            ],
        }

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_source(self, filename, source):
        path = self.root / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")
        return path

    def test_valid_policy(self):
        validate_policy(self.policy)

    def test_invalid_policy(self):
        invalid = dict(self.policy)
        invalid.pop("policy_id")

        with self.assertRaises(CryptoAuditError):
            validate_policy(invalid)

    def test_detect_md5(self):
        self.write_source(
            "app.py",
            "import hashlib\n"
            "hashlib.md5(b'test')\n",
        )

        findings = audit_repository(
            self.root,
            self.policy,
        )

        self.assertEqual(len(findings), 1)
        self.assertEqual(
            findings[0]["id"],
            "CRYPTO-001",
        )

    def test_detect_sha1(self):
        self.write_source(
            "app.py",
            "import hashlib\n"
            "hashlib.sha1(b'test')\n",
        )

        findings = audit_repository(
            self.root,
            self.policy,
        )

        self.assertEqual(len(findings), 1)
        self.assertEqual(
            findings[0]["id"],
            "CRYPTO-002",
        )

    def test_approved_hash(self):
        self.write_source(
            "app.py",
            "import hashlib\n"
            "hashlib.sha256(b'test')\n",
        )

        findings = audit_repository(
            self.root,
            self.policy,
        )

        self.assertEqual(findings, [])

    def test_excluded_directory(self):
        self.write_source(
            "tests/example.py",
            "hashlib.md5(b'test')\n",
        )

        findings = audit_repository(
            self.root,
            self.policy,
        )

        self.assertEqual(findings, [])

    def test_report_generation(self):
        findings = [
            {
                "id": "CRYPTO-001",
                "cwe": "CWE-327",
                "severity": "HIGH",
                "file": "app.py",
                "line": 1,
                "description": "MD5 usage",
                "status": "OPEN",
            }
        ]

        report = build_report(
            self.policy,
            findings,
        )

        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(
            report["summary"]["total_findings"],
            1,
        )

        # Ensure the report is JSON serializable.
        json.dumps(report)


if __name__ == "__main__":
    unittest.main()
