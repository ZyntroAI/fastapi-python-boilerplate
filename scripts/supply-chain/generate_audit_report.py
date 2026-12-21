
#!/usr/bin/env python3
"""
Trivy Supply Chain Audit Report Engine

Features:
- PASS / PENDING / FAIL aggregation
- JSON report generation
- Finding validation
- Severity classification
- GitHub Actions annotations
- GitHub Actions Job Summary
- Atomic JSON writing
- CI/CD exit codes

Python: >= 3.10
Dependencies: Python standard library only
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile

from datetime import datetime, timezone
from pathlib import Path
from typing import Any


VERSION = "2.0.0"

STATUSES = {"PASS", "PENDING", "FAIL"}

SEVERITIES = {
    "CRITICAL",
    "HIGH",
    "MEDIUM",
    "LOW",
    "INFO",
    "UNKNOWN",
}

JOB_STATUS_MAP = {
    "success": "PASS",
    "failure": "FAIL",
    "cancelled": "PENDING",
    "skipped": "PENDING",
}

MAX_INPUT_SIZE = 5 * 1024 * 1024


def utc_now() -> str:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc).isoformat()


def normalize_status(value: Any) -> str:
    """Normalize and validate status."""
    status = str(value or "PENDING").upper()

    if status not in STATUSES:
        raise ValueError(f"Invalid status: {status}")

    return status


def normalize_severity(value: Any) -> str:
    """Normalize finding severity."""
    severity = str(value or "UNKNOWN").upper()

    if severity not in SEVERITIES:
        raise ValueError(f"Invalid severity: {severity}")

    return severity


def load_json(path: Path) -> dict[str, Any]:
    """Load JSON with size and structure validation."""
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")

    if path.stat().st_size > MAX_INPUT_SIZE:
        raise ValueError(f"Input file exceeds size limit: {path}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(f"JSON root must be an object: {path}")

    return data


def normalize_check(check: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize a single audit check."""
    if not isinstance(check, dict):
        raise ValueError("Check must be a JSON object")

    check_id = check.get("id")
    name = check.get("name")

    if not isinstance(check_id, str) or not check_id.strip():
        raise ValueError("Check requires a non-empty id")

    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"Check {check_id} requires a name")

    message = check.get("message", "")

    if not isinstance(message, str):
        raise ValueError(f"Invalid message in check: {check_id}")

    return {
        "id": check_id.strip(),
        "name": name.strip(),
        "status": normalize_status(check.get("status")),
        "message": message.strip(),
    }


def normalize_finding(
    finding: dict[str, Any],
) -> dict[str, Any]:
    """Validate and normalize a security finding."""
    if not isinstance(finding, dict):
        raise ValueError("Finding must be a JSON object")

    finding_id = finding.get("id")
    title = finding.get("title")

    if not isinstance(finding_id, str) or not finding_id.strip():
        raise ValueError("Finding requires a non-empty id")

    if not isinstance(title, str) or not title.strip():
        raise ValueError(f"Finding {finding_id} requires a title")

    severity = normalize_severity(finding.get("severity"))

    line = finding.get("line")

    if line is not None:
        if (
            isinstance(line, bool)
            or not isinstance(line, int)
            or line < 1
        ):
            raise ValueError(f"Invalid line number: {finding_id}")

    status = normalize_status(finding.get("status", "FAIL"))

    file_path = finding.get("file")
    recommendation = finding.get("recommendation", "")

    if file_path is not None and not isinstance(file_path, str):
        raise ValueError(f"Invalid file path: {finding_id}")

    if not isinstance(recommendation, str):
        raise ValueError(f"Invalid recommendation: {finding_id}")

    return {
        "id": finding_id.strip(),
        "title": title.strip(),
        "severity": severity,
        "status": status,
        "file": file_path,
        "line": line,
        "recommendation": recommendation.strip(),
    }


def aggregate_status(
    checks: list[dict[str, Any]],
    findings: list[dict[str, Any]],
    job_status: str,
) -> str:
    """Calculate overall audit status."""

    if job_status == "failure":
        return "FAIL"

    if any(check["status"] == "FAIL" for check in checks):
        return "FAIL"

    if any(finding["status"] == "FAIL" for finding in findings):
        return "FAIL"

    if not checks:
        return "PENDING"

    if any(check["status"] == "PENDING" for check in checks):
        return "PENDING"

    if any(finding["status"] == "PENDING" for finding in findings):
        return "PENDING"

    return "PASS"


def build_report(
    inputs: list[Path],
    job_status: str,
) -> dict[str, Any]:
    """Build the complete audit report."""

    checks = []
    findings = []

    for input_path in inputs:
        data = load_json(input_path)

        source_checks = data.get("checks", [])
        source_findings = data.get("findings", [])

        if not isinstance(source_checks, list):
            raise ValueError("checks must be a JSON array")

        if not isinstance(source_findings, list):
            raise ValueError("findings must be a JSON array")

        checks.extend(
            normalize_check(item)
            for item in source_checks
        )

        findings.extend(
            normalize_finding(item)
            for item in source_findings
        )

    check_ids = [item["id"] for item in checks]

    if len(check_ids) != len(set(check_ids)):
        raise ValueError("Duplicate check IDs detected")

    finding_ids = [item["id"] for item in findings]

    if len(finding_ids) != len(set(finding_ids)):
        raise ValueError("Duplicate finding IDs detected")

    overall_status = aggregate_status(
        checks,
        findings,
        job_status,
    )

    severity_counts = {
        severity: sum(
            finding["severity"] == severity
            for finding in findings
        )
        for severity in sorted(SEVERITIES)
    }

    status_counts = {
        status: sum(
            item["status"] == status
            for item in findings
        )
        for status in sorted(STATUSES)
    }

    return {
        "schema_version": "1.0.0",
        "report_version": VERSION,
        "generated_at": utc_now(),
        "status": overall_status,
        "execution": {
            "job_status": job_status,
            "repository": os.getenv("GITHUB_REPOSITORY"),
            "workflow": os.getenv("GITHUB_WORKFLOW"),
            "run_id": os.getenv("GITHUB_RUN_ID"),
            "run_number": os.getenv("GITHUB_RUN_NUMBER"),
            "event_name": os.getenv("GITHUB_EVENT_NAME"),
            "ref": os.getenv("GITHUB_REF"),
            "sha": os.getenv("GITHUB_SHA"),
        },
        "summary": {
            "total_checks": len(checks),
            "passed_checks": sum(
                item["status"] == "PASS" for item in checks
            ),
            "failed_checks": sum(
                item["status"] == "FAIL" for item in checks
            ),
            "pending_checks": sum(
                item["status"] == "PENDING" for item in checks
            ),
            "total_findings": len(findings),
            "severity_counts": severity_counts,
            "finding_status_counts": status_counts,
        },
        "checks": checks,
        "findings": findings,
    }


def atomic_write_json(
    output: Path,
    report: dict[str, Any],
) -> None:
    """Write report atomically to avoid partial JSON files."""

    output.parent.mkdir(parents=True, exist_ok=True)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=output.parent,
            prefix=f".{output.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = Path(file.name)

            json.dump(
                report,
                file,
                indent=2,
                ensure_ascii=False,
            )

            file.write("\n")
            file.flush()
            os.fsync(file.fileno())

        os.replace(temp_path, output)

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()


def write_github_annotations(
    report: dict[str, Any],
) -> None:
    """Publish audit failures to GitHub Actions."""

    for check in report["checks"]:
        if check["status"] == "FAIL":
            message = check["message"] or check["name"]

            print(
                f"::error title=Audit check failed::{message}"
            )

    for finding in report["findings"]:
        if finding["status"] != "FAIL":
            continue

        file_path = finding.get("file")
        line = finding.get("line")
        title = finding["title"]

        location = ""

        if file_path:
            location = f"file={file_path}"

            if line:
                location += f",line={line}"

        severity = finding["severity"]

        print(
            f"::error {location} "
            f"title={severity}::{title}"
        )


def write_github_summary(
    report: dict[str, Any],
    summary_file: str | None,
) -> None:
    """Write Markdown summary to GitHub Actions."""

    if not summary_file:
        return

    summary = report["summary"]

    lines = [
        "# Trivy Supply Chain Audit",
        "",
        f"**Status:** {report['status']}",
        "",
        "## Checks",
        "",
        f"- Total: {summary['total_checks']}",
        f"- PASS: {summary['passed_checks']}",
        f"- FAIL: {summary['failed_checks']}",
        f"- PENDING: {summary['pending_checks']}",
        "",
        "## Findings",
        "",
        f"- Total: {summary['total_findings']}",
    ]

    for severity, count in summary["severity_counts"].items():
        lines.append(f"- {severity}: {count}")

    lines.extend(["", "## Audit Results", ""])

    for check in report["checks"]:
        lines.append(
            f"- **{check['status']}** — {check['name']}: "
            f"{check['message']}"
        )

    lines.extend(["", "## Security Findings", ""])

    for finding in report["findings"]:
        location = finding.get("file") or "Unknown location"

        if finding.get("line"):
            location += f":{finding['line']}"

        lines.append(
            f"- **{finding['severity']} / {finding['status']}** "
            f"— {finding['title']} ({location})"
        )

    with Path(summary_file).open(
        "a",
        encoding="utf-8",
    ) as file:
        file.write("\n".join(lines) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate Trivy Supply Chain Audit Report"
    )

    parser.add_argument(
        "--input",
        action="append",
        type=Path,
        default=[],
        help="Input JSON file. Can be specified multiple times.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Output JSON report path.",
    )

    parser.add_argument(
        "--status",
        choices=["success", "failure", "cancelled", "skipped"],
        default="success",
        help="GitHub Actions job status.",
    )

    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return non-zero for FAIL or PENDING.",
    )

    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        report = build_report(
            args.input,
            args.status,
        )

        atomic_write_json(args.output, report)

        write_github_annotations(report)

        write_github_summary(
            report,
            os.getenv("GITHUB_STEP_SUMMARY"),
        )

        print(
            json.dumps(
                {
                    "status": report["status"],
                    "output": str(args.output),
                    "summary": report["summary"],
                },
                indent=2,
            )
        )

        if report["status"] == "FAIL":
            return 1

        if args.strict and report["status"] == "PENDING":
            return 2

        return 0

    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(
            f"::error title=Report generation failed::{exc}",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    sys.exit(main())
