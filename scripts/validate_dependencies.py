
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent

FILES = [
    ROOT / "requirements.txt",
    ROOT / "requirements-dev.txt",
]

def validate():
    errors = []

    for file in FILES:
        if not file.exists():
            continue

        for line_number, line in enumerate(
            file.read_text(encoding="utf-8").splitlines(),
            start=1,
        ):
            value = line.strip()

            if not value or value.startswith("#"):
                continue

            if value.startswith(("-r ", "--")):
                continue

            if value.startswith("git+") and "@" not in value:
                errors.append(
                    f"{file.name}:{line_number}: "
                    "Git dependency requires a revision"
                )

    if errors:
        print("\n".join(errors))
        return 1

    print("Dependency validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(validate())
