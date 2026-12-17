
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]

SECRET_NAME = re.compile(
    r"VITE_[A-Z0-9_]*(KEY|SECRET|TOKEN|PASSWORD|CREDENTIAL)",
    re.IGNORECASE,
)

IGNORED = {
    "node_modules",
    ".git",
    ".next",
    "dist",
    "build",
    ".venv",
    "__pycache__",
}

def main() -> int:
    errors = []

    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue

        if any(part in IGNORED for part in path.parts):
            continue

        if path.suffix not in {
            ".ts", ".tsx", ".js", ".jsx",
            ".json", ".env", ".example",
        } and path.name != ".env.example":
            continue

        try:
            content = path.read_text(
                encoding="utf-8",
                errors="ignore",
            )
        except OSError:
            continue

        for line_number, line in enumerate(
            content.splitlines(),
            start=1,
        ):
            if SECRET_NAME.search(line):
                errors.append(
                    f"{path.relative_to(ROOT)}:{line_number}: "
                    "Potential frontend secret variable"
                )

    if errors:
        print("\n".join(errors))
        return 1

    print("PASS: No VITE_ secret variables found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
