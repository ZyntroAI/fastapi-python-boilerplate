from future import annotations

import sys
from pathlib import Path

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
".pytest_cache",
".mypy_cache",
".ruff_cache",
}

def find_python_files() -> list[Path]:
return sorted(
path
for path in ROOT.rglob("*.py")
if path.is_file()
and not any(
part in EXCLUDED_DIRS
for part in path.relative_to(ROOT).parts
)
)

def validate_python_files() -> list[str]:
errors: list[str] = []

for path in find_python_files():
    try:
        source = path.read_text(encoding="utf-8")
        compile(
            source,
            str(path),
            "exec",
            dont_inherit=True,
        )
    except SyntaxError as exc:
        errors.append(
            f"{path.relative_to(ROOT)}:"
            f"{exc.lineno}:{exc.offset}: {exc.msg}"
        )
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(
            f"{path.relative_to(ROOT)}: cannot read file: {exc}"
        )

return errors

def main() -> int:
errors = validate_python_files()

if errors:
    print("Python syntax validation failed:")
    for error in errors:
        print(f" - {error}")
    return 1

print(
    f"Python syntax validation passed: "
    f"{len(find_python_files())} files checked."
)
return 0

if name == "main":
sys.exit(main())
