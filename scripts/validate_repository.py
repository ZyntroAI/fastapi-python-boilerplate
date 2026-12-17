from future import annotations

import sys
from pathlib import Path

ROOT = Path(file).resolve().parents[1]

REQUIRED_DIRECTORIES = [
".github",
".github/workflows",
"docs",
"docs/adr",
"scripts",
]

REQUIRED_FILES = [
"README.md",
"SECURITY.md",
"CONTRIBUTING.md",
"docs/ARCHITECTURE.md",
"docs/CI_CD.md",
"docs/SECURITY.md",
"docs/adr/README.md",
"docs/adr/ADR_TEMPLATE.md",
"scripts/validate_docs.py",
]

def validate_paths() -> list[str]:
errors: list[str] = []

for relative_path in REQUIRED_DIRECTORIES:
    path = ROOT / relative_path

    if not path.is_dir():
        errors.append(f"Missing required directory: {relative_path}")

for relative_path in REQUIRED_FILES:
    path = ROOT / relative_path

    if not path.is_file():
        errors.append(f"Missing required file: {relative_path}")

return errors

def main() -> int:
errors = validate_paths()

if errors:
    print("Repository structure validation failed:")
    for error in errors:
        print(f" - {error}")
    return 1

print("Repository structure validation passed.")
return 0

if name == "main":
sys.exit(main())
