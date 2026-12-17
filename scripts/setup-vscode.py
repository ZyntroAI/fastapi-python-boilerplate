
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "workspace.json"
VSCODE = ROOT / ".vscode"
LOG_DIR = ROOT / "logs"


def load_config() -> dict:
    if not CONFIG.exists():
        raise FileNotFoundError(CONFIG)

    return json.loads(CONFIG.read_text(encoding="utf-8"))


def run_command(command: list[str]) -> bool:
    try:
        result = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=60
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def check_environment(config: dict) -> dict:
    runtime = config.get("runtime", {})
    results = {}

    commands = {
        "node": "node",
        "python": sys.executable,
        "docker": "docker",
        "git": "git"
    }

    for name, enabled in runtime.items():
        if not enabled:
            continue

        executable = commands.get(name, name)
        results[name] = {
            "available": shutil.which(executable) is not None
        }

    return results


def install_extensions(config: dict) -> dict:
    cli = shutil.which("code")

    if not cli:
        return {"status": "SKIPPED", "reason": "VS Code CLI unavailable"}

    results = {}

    for extension in config.get("extensions", []):
        results[extension] = (
            "PASS" if run_command(
                [cli, "--install-extension", extension]
            ) else "FAIL"
        )

    return results


def write_log(data: dict) -> None:
    LOG_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )

    log_file = LOG_DIR / f"vscode_setup_{timestamp}.json"

    log_file.write_text(
        json.dumps(data, indent=2),
        encoding="utf-8"
    )


def main() -> int:
    config = load_config()

    report = {
        "workspace": config["workspace"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "environment": check_environment(config),
        "extensions": {}
    }

    automation = config.get("automation", {})

    if automation.get("install_extensions", False):
        report["extensions"] = install_extensions(config)

    if automation.get("create_logs", True):
        write_log(report)

    print(json.dumps(report, indent=2))

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print(f"SETUP FAILED: {error}", file=sys.stderr)
        sys.exit(1)
