
import json
import sys
from pathlib import Path

REPORT_DIR = Path("reports")

def validate_sbom(path: Path) -> bool:
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("SBOM must be a JSON object")

        if "bomFormat" not in data:
            raise ValueError("Missing bomFormat")

        if data["bomFormat"] != "CycloneDX":
            raise ValueError("Invalid SBOM format")

        if "specVersion" not in data:
            raise ValueError("Missing specVersion")

        if "components" not in data:
            raise ValueError("Missing components")

        print(f"PASS: {path}")
        return True

    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: {path}: {exc}")
        return False


def main() -> int:
    files = list(REPORT_DIR.glob("sbom-*.json"))

    if not files:
        print("No SBOM files found.")
        return 1

    results = [validate_sbom(file) for file in files]

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
