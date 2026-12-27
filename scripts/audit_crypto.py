
#!/usr/bin/env python3
"""
ZyntroAI Cryptographic Security Auditor

Purpose:
    Detect selected weak cryptographic APIs and protocols.

Related CWE:
    CWE-327
    CWE-328

Usage:
    python scripts/audit_crypto.py
    python scripts/audit_crypto.py --root .
    python scripts/audit_crypto.py --output security/reports/cryptography-audit.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys

from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_POLICY = Path("security/policies/cwe-327-policy.json")

SEVERITY_ORDER = {
    "LOW": 1,
    "MEDIUM": 2,
    "HIGH": 3,
    "CRITICAL": 4,
}


class CryptoAuditError(Exception):
    """Raised when audit configuration is invalid."""


def load_json(path: Path) -> dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError as exc:
        raise CryptoAuditError(f"File not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise CryptoAuditError(
            f"Invalid JSON in {path}: {exc}"
        ) from exc

    if not isinstance(data, dict):
        raise CryptoAuditError(
            f"Expected a JSON object: {path}"
        )

    return data


def validate_policy(policy: dict[str, Any]) -> None:
    required = {
        "policy_version",
        "policy_id",
        "enabled",
        "scan_extensions",
        "exclude_directories",
        "rules",
        "severity_threshold",
        "fail_on_findings",
        "report",
    }

    missing = required - policy.keys()

    if missing:
        raise CryptoAuditError(
            f"Missing policy fields: {sorted(missing)}"
        )

    if not isinstance(policy["enabled"], bool):
        raise CryptoAuditError(
            "Policy enabled must be a boolean."
        )

    if not isinstance(policy["rules"], list):
        raise CryptoAuditError(
            "Policy rules must be a list."
        )

    if not isinstance(policy["scan_extensions"], list):
        raise CryptoAuditError(
            "scan_extensions must be a list."
        )

    if not isinstance(policy["exclude_directories"], list):
        raise CryptoAuditError(
            "exclude_directories must be a list."
        )

    threshold = policy["severity_threshold"]

    if threshold not in SEVERITY_ORDER:
        raise CryptoAuditError(
            f"Invalid severity threshold: {threshold}"
        )

    rule_ids: set[str] = set()

    for rule in policy["rules"]:
        if not isinstance(rule, dict):
            raise CryptoAuditError("Each rule must be an object.")

        for field in ("id", "severity", "description", "pattern"):
            if not isinstance(rule.get(field), str) or not rule[field]:
                raise CryptoAuditError(
                    f"Invalid rule field: {field}"
                )

        if rule["id"] in rule_ids:
            raise CryptoAuditError(
                f"Duplicate rule ID: {rule['id']}"
            )

        rule_ids.add(rule["id"])

        if rule["severity"] not in SEVERITY_ORDER:
            raise CryptoAuditError(
                f"Invalid severity in {rule['id']}"
            )

        try:
            re.compile(rule["pattern"])
        except re.error as exc:
            raise CryptoAuditError(
                f"Invalid regex in {rule['id']}: {exc}"
            ) from exc


def should_exclude(
    path: Path,
    excluded_directories: set[str],
) -> bool:
    return any(
        part in excluded_directories
        for part in path.parts
    )


def scan_file(
    path: Path,
    rules: list[dict[str, Any]],
    root: Path,
    threshold: str,
) -> list[dict[str, Any]]:
    findings = []

    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return findings

    relative_path = str(path.relative_to(root))

    for rule in rules:
        if SEVERITY_ORDER[rule["severity"]] < SEVERITY_ORDER[threshold]:
            continue

        pattern = re.compile(rule["pattern"])

        for line_number, line in enumerate(
            source.splitlines(),
            start=1,
        ):
            if pattern.search(line):
                findings.append({
                    "id": rule["id"],
                    "cwe": "CWE-327",
                    "severity": rule["severity"],
                    "file": relative_path,
                    "line": line_number,
                    "description": rule["description"],
                    "status": "OPEN",
                })

    return findings


def audit_repository(
    root: Path,
    policy: dict[str, Any],
) -> list[dict[str, Any]]:
    findings = []

    extensions = set(policy["scan_extensions"])
    excluded = set(policy["exclude_directories"])

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue

        if path.suffix not in extensions:
            continue

        if should_exclude(path.relative_to(root), excluded):
            continue

        findings.extend(
            scan_file(
                path=path,
                rules=policy["rules"],
                root=root,
                threshold=policy["severity_threshold"],
            )
        )

    return findings


def build_report(
    policy: dict[str, Any],
    findings: list[dict[str, Any]],
) -> dict[str, Any]:
    counts = {
        severity: sum(
            item["severity"] == severity
            for item in findings
        )
        for severity in SEVERITY_ORDER
    }

    return {
        "report_version": "1.0.0",
        "policy_id": policy["policy_id"],
        "cwe": "CWE-327",
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "status": "FAIL" if findings else "PASS",
        "summary": {
            "total_findings": len(findings),
            "severity": counts,
        },
        "findings": findings,
        "limitations": [
            "Static regex analysis only.",
            "Indirect imports may not be detected.",
            "Dynamic execution may not be detected.",
            "Cryptographic configuration requires separate review.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="ZyntroAI CWE-327 Cryptographic Auditor"
    )

    parser.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="Repository root directory.",
    )

    parser.add_argument(
        "--policy",
        type=Path,
        default=DEFAULT_POLICY,
        help="Path to CWE-327 policy JSON.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional JSON report output path.",
    )

    args = parser.parse_args()

    root = args.root.resolve()
    policy_path = (
        args.policy
        if args.policy.is_absolute()
        else root / args.policy
    )

    try:
        if not root.is_dir():
            raise CryptoAuditError(
                f"Repository root does not exist: {root}"
            )

        policy = load_json(policy_path)
        validate_policy(policy)

        if not policy["enabled"]:
            print("Cryptographic audit is disabled.")
            return 0

        findings = audit_repository(root, policy)
        report = build_report(policy, findings)

        output = json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
        )

        if args.output:
            output_path = (
                args.output
                if args.output.is_absolute()
                else root / args.output
            )

            output_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            output_path.write_text(
                output + "\n",
                encoding="utf-8",
            )

        print(output)

        print(
            f"\nAudit status: {report['status']}"
            f"\nTotal findings: {len(findings)}"
        )

        if findings and policy["fail_on_findings"]:
            return 1

        return 0

    except CryptoAuditError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
