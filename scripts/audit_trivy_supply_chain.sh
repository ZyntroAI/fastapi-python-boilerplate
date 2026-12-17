
#!/usr/bin/env bash

set -euo pipefail

echo "========================================"
echo "Trivy Supply Chain Security Audit"
echo "========================================"

SEARCH_DIRS=(
  ".github"
  ".fix"
  "scripts"
  "docker"
)

PATTERN='aquasecurity/(trivy-action|setup-trivy)@(master|main|[0-9])|aquasec/trivy:(0\.69\.4|0\.69\.5|0\.69\.6|latest)'

FOUND=0

for dir in "${SEARCH_DIRS[@]}"; do
  [[ -d "$dir" ]] || continue

  if grep -RInE \
    --exclude-dir=.git \
    --exclude-dir=node_modules \
    "$PATTERN" "$dir"; then
    FOUND=1
  fi
done

if [[ "$FOUND" -eq 1 ]]; then
  echo "::error::Unsafe or unverified Trivy references found"
  exit 1
fi

echo "PASS: No known unsafe Trivy references found"
