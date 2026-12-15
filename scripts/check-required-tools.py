
import shutil
import sys

TOOLS = [
    "git",
    "node",
    "npm",
    "docker",
    "kubectl",
]

def main():
    failed = []

    for tool in TOOLS:
        available = shutil.which(tool) is not None
        status = "PASS" if available else "MISSING"

        print(f"[{status}] {tool}")

        if not available:
            failed.append(tool)

    print(f"\nTotal missing: {len(failed)}")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
