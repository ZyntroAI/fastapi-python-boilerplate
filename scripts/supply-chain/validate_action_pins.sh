#!/usr/bin/env bash

set -Eeuo pipefail

readonly WORKFLOW_DIR=".github/workflows"

echo "=========================================="
echo " GitHub Actions Supply Chain Validator"
echo "=========================================="

if ! command -v python3 >/dev/null 2>&1; then
  echo "::error::Python 3 is required"
  exit 1
fi

if [[ ! -d "$WORKFLOW_DIR" ]]; then
  echo "::error::Workflow directory not found: $WORKFLOW_DIR"
  exit 1
fi

python3 - "$WORKFLOW_DIR" <<'PY'
import re
import sys
from pathlib import Path

workflow_dir = Path(sys.argv[1])

SHA_PATTERN = re.compile(r"^[a-fA-F0-9]{40}$")
USES_PATTERN = re.compile(
    r"""^\s*uses:\s*(['"]?)([^\s'"#]+)\1\s*(?:#.*)?$"""
)

errors = []
checked = 0
trivy_checked = 0

workflow_files = sorted(
    list(workflow_dir.rglob("*.yml"))
    + list(workflow_dir.rglob("*.yaml"))
)

if not workflow_files:
    print("::error::No workflow files found")
    sys.exit(1)

for workflow in workflow_files:
    try:
        lines = workflow.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        errors.append((workflow, 0, f"Cannot read file: {exc}"))
        continue

    for line_number, line in enumerate(lines, start=1):
        match = USES_PATTERN.match(line)

        if not match:
            continue

        reference = match.group(2)

        # Local reusable workflows and local actions.
        if reference.startswith("./"):
            continue

        # Docker-based actions require a separate image policy.
        if reference.startswith("docker://"):
            if "@sha256:" not in reference:
                errors.append((
                    workflow,
                    line_number,
                    f"Docker action must use a digest: {reference}"
                ))
            continue

        if "@" not in reference:
            errors.append((
                workflow,
                line_number,
                f"Action reference has no pinned SHA: {reference}"
            ))
            continue

        action_name, revision = reference.rsplit("@", 1)

        if not action_name or not SHA_PATTERN.fullmatch(revision):
            errors.append((
                workflow,
                line_number,
                f"Action must use a 40-character commit SHA: {reference}"
            ))
            continue

        checked += 1

        if action_name.startswith("aquasecurity/trivy-action"):
            trivy_checked += 1

print(f"Workflow files: {len(workflow_files)}")
print(f"SHA-pinned references: {checked}")
print(f"Trivy references: {trivy_checked}")

if errors:
    for file, line, message in errors:
        print(
            f"::error file={file},line={line}::{message}"
        )

    print(f"FAIL: {len(errors)} policy violation(s)")
    sys.exit(1)

print("PASS: All external Action references satisfy SHA policy")
PY
