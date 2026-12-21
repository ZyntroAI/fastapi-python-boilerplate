#!/usr/bin/env bash

set -euo pipefail

CONFIG_FILES=(
  ".trivy.yaml"
  "trivy.yaml"
  "trivy.yml"
)

FOUND=false

for file in "${CONFIG_FILES[@]}"; do
  if [[ -f "$file" ]]; then
    echo "Found Trivy configuration: $file"
    FOUND=true
  fi
done

if [[ "$FOUND" == "false" ]]; then
  echo "INFO: No Trivy configuration found"
fi

echo "PASS: Configuration discovery completed"
