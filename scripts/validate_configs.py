from future import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(file).resolve().parents[1]

EXCLUDED_DIRS = {
".git",
".venv",
"venv",
"env",
"node_modules",
"vendor",
"dist",
"build",
"pycache",
".next",
".pytest_cache",
}

YAML_SUFFIXES = {".yaml", ".yml"}

def should_skip(path: Path) -> bool:
return any(part in EXCLUDED_DIRS for part in path.parts)

def find_files(suffixes: set[str]) -> list[Path]:
return sorted(
path
for path in ROOT.rglob("*")
if path.is_file()
and path.suffix.lower() in suffixes
and not should_skip(path.relative_to(ROOT))
)

def validate_yaml() -> list[str]:
errors: list[str] = []

for path in find_files(YAML_SUFFIXES):
    try:
        content = path.read_text(encoding="utf-8")
        yaml.compose(content, Loader=yaml.BaseLoader)
    except yaml.YAMLError as exc:
        errors.append(
            f"{path.relative_to(ROOT)}: invalid YAML: {exc}"
        )
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(
            f"{path.relative_to(ROOT)}: cannot read file: {exc}"
        )

return errors

def validate_json() -> list[str]:
errors: list[str] = []

for path in find_files({".json"}):
    try:
        with path.open("r", encoding="utf-8") as file:
            json.load(file)
    except json.JSONDecodeError as exc:
        errors.append(
            f"{path.relative_to(ROOT)}: invalid JSON "
            f"at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        )
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(
            f"{path.relative_to(ROOT)}: cannot read file: {exc}"
        )

return errors

def main() -> int:
errors = validate_yaml() + validate_json()

if errors:
    print("Configuration validation failed:")
    for error in errors:
        print(f" - {error}")
    return 1

yaml_count = len(find_files(YAML_SUFFIXES))
json_count = len(find_files({".json"}))

print("Configuration validation passed.")
print(f"YAML files checked: {yaml_count}")
print(f"JSON files checked: {json_count}")

return 0

if name == "main":
sys.exit(main())
