
#!/usr/bin/env bash

set -euo pipefail

WORKFLOW_DIR=".github/workflows"

if [[ ! -d "$WORKFLOW_DIR" ]]; then
  echo "::error::Workflow directory not found"
  exit 1
fi

echo "Auditing GitHub Action references..."

if grep -RInE \
  'aquasecurity/trivy-action@(master|main)([[:space:]]|$)' \
  "$WORKFLOW_DIR"; then

  echo "::error::Mutable Trivy Action reference detected"
  exit 1
fi

echo "PASS: No mutable Trivy branches detected"
