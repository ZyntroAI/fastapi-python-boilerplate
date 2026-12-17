
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    ROOT / "requirements.txt",
]

OPTIONAL_FILES = [
    ROOT / "requirements-dev.txt",
]

def main() -> int:
    errors = []

    for path in REQUIRED_FILES:
        if not path.is_file():
            errors.append(f"Missing required file: {path.name}")

    for path in REQUIRED_FILES + OPTIONAL_FILES:
        if not path.is_file():
            continue

        try:
            content = path.read_text(encoding="utf-8")
        except OSError as exc:
            errors.append(f"Cannot read {path.name}: {exc}")
            continue

        if not content.strip():
            errors.append(f"Empty dependency file: {path.name}")

    if errors:
        print("DEPENDENCY VALIDATION FAILED")
        for error in errors:
            print(f"[ERROR] {error}")
        return 1

    print("DEPENDENCY VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
