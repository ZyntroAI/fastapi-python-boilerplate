
"""
Environment Configuration Validator
====================================

Validates:
1. .env.example exists.
2. Environment variable syntax.
3. Duplicate environment variables.
4. Required environment variables.
5. VITE_ secret exposure.
6. Pydantic Settings validation.
7. .env is not tracked by Git.

Usage:
    python scripts/validate_env_example.py
"""

from __future__ import annotations

import re
import subprocess
import sys

from pathlib import Path
from typing import Any

from dotenv import dotenv_values
from pydantic import ValidationError

from app.config import Settings


# =====================================================
# Paths
# =====================================================

ROOT = Path(__file__).resolve().parents[1]

ENV_FILE = ROOT / ".env.example"


# =====================================================
# Validation Rules
# =====================================================

REQUIRED_KEYS = {
    "ENV",
    "DATABASE_URL",
    "JWT_SECRET",
    "CORS_ORIGINS",
}

OPTIONAL_SECRET_KEYS = {
    "GROQ_API_KEY",
    "ANTHROPIC_API_KEY",
    "HOOK_SECRET",
    "JWT_SECRET",
}

SAFE_EXAMPLE_SECRETS = {
    "dev-only-insecure-secret",
    "change-me",
    "change-me-in-production",
    "your-secret-here",
    "your-api-key-here",
}

KEY_PATTERN = re.compile(
    r"^[A-Za-z_][A-Za-z0-9_]*$"
)

FRONTEND_SECRET_PATTERN = re.compile(
    r"^VITE_.*(KEY|SECRET|TOKEN|PASSWORD|CREDENTIAL)",
    re.IGNORECASE,
)

SECRET_VALUE_PATTERN = re.compile(
    r"^(sk-[A-Za-z0-9_-]{12,}|gsk_[A-Za-z0-9_-]{12,})$"
)


# =====================================================
# Result Handler
# =====================================================

class ValidationResult:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.passed: list[str] = []

    def success(self, message: str) -> None:
        self.passed.append(message)
        print(f"PASS: {message}")

    def error(self, message: str) -> None:
        self.errors.append(message)
        print(f"FAIL: {message}", file=sys.stderr)

    @property
    def ok(self) -> bool:
        return not self.errors


result = ValidationResult()


# =====================================================
# 1. Check File
# =====================================================

def check_file() -> bool:

    if not ENV_FILE.exists():
        result.error(".env.example does not exist")
        return False

    if not ENV_FILE.is_file():
        result.error(".env.example is not a file")
        return False

    result.success(".env.example exists")
    return True


# =====================================================
# 2. Parse Environment Variables
# =====================================================

def parse_environment_file() -> dict[str, str]:

    content = ENV_FILE.read_text(
        encoding="utf-8"
    )

    if not content.endswith("\n"):
        result.error(
            ".env.example must end with a newline"
        )

    seen: set[str] = set()

    for line_number, raw_line in enumerate(
        content.splitlines(),
        start=1,
    ):

        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        if line.startswith("export "):
            line = line.removeprefix("export ").strip()

        if "=" not in line:
            result.error(
                f"Invalid syntax at line {line_number}"
            )
            continue

        key = line.split("=", 1)[0].strip()

        if not KEY_PATTERN.fullmatch(key):
            result.error(
                f"Invalid variable name at line {line_number}: {key}"
            )
            continue

        normalized_key = key.upper()

        if normalized_key in seen:
            result.error(
                f"Duplicate environment variable: {key}"
            )

        seen.add(normalized_key)

    values: dict[str, Any] = dict(
        dotenv_values(ENV_FILE)
    )

    return {
        key.upper(): str(value)
        for key, value in values.items()
        if value is not None
    }


# =====================================================
# 3. Required Variables
# =====================================================

def validate_required_keys(
    values: dict[str, str],
) -> None:

    missing = REQUIRED_KEYS - values.keys()

    if missing:
        result.error(
            "Missing required variables: "
            + ", ".join(sorted(missing))
        )
        return

    result.success(
        "All required environment variables exist"
    )


# =====================================================
# 4. Frontend Secret Protection
# =====================================================

def validate_frontend_secrets(
    values: dict[str, str],
) -> None:

    found = [
        key
        for key in values
        if FRONTEND_SECRET_PATTERN.match(key)
    ]

    if found:
        result.error(
            "Frontend secret exposure detected: "
            + ", ".join(found)
        )
        return

    result.success(
        "No VITE_ secret variables detected"
    )


# =====================================================
# 5. Example Secret Protection
# =====================================================

def validate_example_secrets(
    values: dict[str, str],
) -> None:

    errors: list[str] = []

    for key, value in values.items():

        if key not in OPTIONAL_SECRET_KEYS:
            continue

        if not value:
            continue

        if value.lower() in SAFE_EXAMPLE_SECRETS:
            continue

        if SECRET_VALUE_PATTERN.match(value):
            errors.append(key)

    if errors:
        result.error(
            "Possible real credentials in .env.example: "
            + ", ".join(errors)
        )
        return

    result.success(
        "No obvious real API credentials in .env.example"
    )


# =====================================================
# 6. Pydantic Settings Validation
# =====================================================

def validate_pydantic_settings(
    values: dict[str, str],
) -> None:

    # Normalize environment variable names to
    # Pydantic Settings field names.
    normalized: dict[str, Any] = {}

    for key, value in values.items():

        field_name = key.lower()

        if key in OPTIONAL_SECRET_KEYS and not value:
            normalized[field_name] = None
            continue

        normalized[field_name] = value

    try:

        settings = Settings(
            _env_file=None,
            **normalized,
        )

        if settings.env not in {
            "development",
            "test",
            "uat",
            "production",
        }:
            result.error(
                f"Unsupported environment: {settings.env}"
            )
            return

        result.success(
            "Pydantic Settings validation passed"
        )

    except ValidationError as exc:

        for error in exc.errors():

            location = ".".join(
                str(item)
                for item in error["loc"]
            )

            result.error(
                f"Pydantic validation error: {location} "
                f"({error['type']})"
            )

    except Exception as exc:

        result.error(
            f"Settings initialization failed: {exc}"
        )


# =====================================================
# 7. Git Security Check
# =====================================================

def validate_git_tracking() -> None:

    process = subprocess.run(
        [
            "git",
            "ls-files",
            "--error-unmatch",
            ".env",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    if process.returncode == 0:

        result.error(
            ".env is tracked by Git. Remove it from tracking."
        )
        return

    result.success(
        ".env is not tracked by Git"
    )


# =====================================================
# 8. Git Ignore Check
# =====================================================

def validate_gitignore() -> None:

    gitignore = ROOT / ".gitignore"

    if not gitignore.exists():
        result.error(".gitignore does not exist")
        return

    process = subprocess.run(
        [
            "git",
            "check-ignore",
            ".env",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    if process.returncode != 0:
        result.error(
            ".env is not ignored by .gitignore"
        )
        return

    result.success(
        ".env is ignored by Git"
    )


# =====================================================
# Main
# =====================================================

def main() -> int:

    print("=" * 55)
    print("Environment Configuration Validation")
    print("=" * 55)

    if not check_file():
        return 1

    values = parse_environment_file()

    validate_required_keys(values)

    validate_frontend_secrets(values)

    validate_example_secrets(values)

    validate_pydantic_settings(values)

    validate_git_tracking()

    validate_gitignore()

    print("\n" + "=" * 55)
    print("VALIDATION SUMMARY")
    print("=" * 55)

    print(f"Passed : {len(result.passed)}")
    print(f"Failed : {len(result.errors)}")

    if result.ok:

        print("\nRESULT: PASS")
        return 0

    print("\nRESULT: FAIL")

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
