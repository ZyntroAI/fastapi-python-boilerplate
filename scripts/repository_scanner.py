
#!/usr/bin/env python3
"""
Repository Engineering Scanner
Version: 2.1.0

Read-only repository inspection tool.
Python 3.10+
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import sys

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


VERSION = "2.1.0"

DEFAULT_CONFIG: dict[str, Any] = {
    "exclude_dirs": [
        ".git", ".venv", "venv", "__pycache__",
        "node_modules", ".next", "dist", "build",
        ".pytest_cache", ".mypy_cache", ".ruff_cache",
        "coverage", ".tox"
    ],
    "exclude_files": [
        ".DS_Store", "Thumbs.db"
    ],
    "exclude_patterns": [
        "*.pyc", "*.pyo", "*.min.js", "*.map"
    ],
    "required_docs": [
        "README.md",
        "CONTRIBUTING.md",
        "CHANGELOG.md",
        "SECURITY.md"
    ],
    "markers": [
        "TODO", "FIXME", "HACK", "XXX"
    ],
    "manifest_files": [
        "pyproject.toml",
        "requirements.txt",
        "requirements-dev.txt",
        "Pipfile",
        "package.json",
        "Cargo.toml",
        "go.mod",
        "Gemfile",
        "composer.json"
    ],
    "workflow_dir": ".github/workflows",
    "max_file_size_mb": 10
}

LANGUAGES = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript React",
    ".ts": "TypeScript",
    ".tsx": "TypeScript React",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".kt": "Kotlin",
    ".php": "PHP",
    ".rb": "Ruby",
    ".sh": "Shell",
    ".ps1": "PowerShell",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".json": "JSON",
    ".toml": "TOML",
    ".md": "Markdown",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sql": "SQL",
    ".xml": "XML",
    ".tf": "Terraform",
    ".dockerfile": "Dockerfile"
}

SENSITIVE_NAME_PATTERNS = [
    ".env",
    "id_rsa",
    "id_ed25519",
    "credentials.json",
    "service-account.json",
    "private.key",
    "private.pem"
]


def load_config(config_path: Path | None) -> dict[str, Any]:
    """Load configuration and merge it with defaults."""

    config = dict(DEFAULT_CONFIG)

    if config_path is None:
        return config

    if not config_path.is_file():
        raise FileNotFoundError(
            f"Configuration not found: {config_path}"
        )

    with config_path.open("r", encoding="utf-8") as file:
        custom = json.load(file)

    if not isinstance(custom, dict):
        raise ValueError("Configuration root must be a JSON object")

    config.update(custom)
    return config


def is_excluded(
    path: Path,
    root: Path,
    config: dict[str, Any]
) -> bool:
    """Check whether a file or directory should be excluded."""

    relative = path.relative_to(root)
    parts = relative.parts

    if any(part in config["exclude_dirs"] for part in parts):
        return True

    if path.name in config["exclude_files"]:
        return True

    relative_text = relative.as_posix()

    return any(
        fnmatch.fnmatch(path.name, pattern)
        or fnmatch.fnmatch(relative_text, pattern)
        for pattern in config["exclude_patterns"]
    )


def discover_files(
    root: Path,
    config: dict[str, Any]
) -> list[Path]:
    """Discover repository files without following symlinks."""

    discovered = []

    for current, dirs, files in os.walk(
        root,
        topdown=True,
        followlinks=False
    ):
        current_path = Path(current)

        dirs[:] = [
            name for name in dirs
            if not is_excluded(
                current_path / name, root, config
            )
            and not (current_path / name).is_symlink()
        ]

        for filename in files:
            path = current_path / filename

            if path.is_symlink():
                continue

            if not is_excluded(path, root, config):
                discovered.append(path)

    return sorted(discovered)


def detect_language(path: Path) -> str:
    """Identify language by file extension."""

    if path.name.lower() == "dockerfile":
        return "Dockerfile"

    return LANGUAGES.get(path.suffix.lower(), "Other")


def inspect_markers(
    path: Path,
    root: Path,
    markers: list[str]
) -> list[dict[str, Any]]:
    """Find development markers in readable text files."""

    findings = []

    try:
        if path.stat().st_size > 1_000_000:
            return findings

        content = path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        for line_number, line in enumerate(
            content.splitlines(), start=1
        ):
            for marker in markers:
                pattern = rf"\b{re.escape(marker)}\b"

                if re.search(pattern, line):
                    findings.append({
                        "type": "development_marker",
                        "marker": marker,
                        "file": path.relative_to(root).as_posix(),
                        "line": line_number,
                        "description": line.strip()[:250],
                        "status": "PENDING"
                    })

    except (OSError, UnicodeError):
        pass

    return findings


def analyze_repository(
    root: Path,
    config: dict[str, Any]
) -> dict[str, Any]:
    """Perform read-only repository analysis."""

    root = root.resolve()

    if not root.is_dir():
        raise NotADirectoryError(
            f"Repository directory not found: {root}"
        )

    files = discover_files(root, config)

    languages = Counter()
    directories = set()
    manifests = []
    documentation = []
    workflows = []
    markers = []
    large_files = []
    sensitive_names = []

    for path in files:
        relative = path.relative_to(root)
        relative_text = relative.as_posix()

        if len(relative.parts) > 1:
            directories.add(relative.parts[0])

        language = detect_language(path)
        if language != "Other":
            languages[language] += 1

        if path.name in config["manifest_files"]:
            manifests.append(relative_text)

        if path.suffix.lower() == ".md":
            documentation.append(relative_text)

        if relative_text.startswith(
            config["workflow_dir"].rstrip("/") + "/"
        ):
            if path.suffix.lower() in {".yml", ".yaml"}:
                workflows.append(relative_text)

        try:
            size = path.stat().st_size

            if size > config["max_file_size_mb"] * 1024 * 1024:
                large_files.append({
                    "file": relative_text,
                    "size_bytes": size
                })
        except OSError:
            continue

        if any(
            token in path.name.lower()
            for token in SENSITIVE_NAME_PATTERNS
        ):
            sensitive_names.append(relative_text)

        if path.suffix.lower() in {
            ".py", ".js", ".jsx", ".ts", ".tsx",
            ".go", ".rs", ".java", ".php", ".rb",
            ".sh", ".yml", ".yaml", ".md"
        }:
            markers.extend(
                inspect_markers(
                    path, root, config["markers"]
                )
            )

    existing_root_files = {
        path.name for path in root.iterdir()
        if path.is_file()
    }

    missing_docs = [
        name for name in config["required_docs"]
        if name not in existing_root_files
    ]

    findings = []

    for name in missing_docs:
        findings.append({
            "type": "missing_documentation",
            "file": name,
            "severity": "LOW",
            "status": "PENDING"
        })

    for item in markers:
        findings.append({
            **item,
            "severity": "INFO"
        })

    for name in sensitive_names:
        findings.append({
            "type": "sensitive_filename",
            "file": name,
            "severity": "HIGH",
            "status": "PENDING",
            "description": (
                "Review this file for exposed credentials "
                "or private key material."
            )
        })

    for item in large_files:
        findings.append({
            "type": "large_file",
            **item,
            "severity": "LOW",
            "status": "PENDING"
        })

    status = "FAIL" if sensitive_names else (
        "PENDING" if findings else "PASS"
    )

    return {
        "schema_version": "1.0",
        "scanner_version": VERSION,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "repository": {
            "name": root.name,
            "root": str(root)
        },
        "summary": {
            "status": status,
            "total_files": len(files),
            "total_directories": len(directories),
            "languages": dict(languages),
            "documentation_count": len(documentation),
            "manifest_count": len(manifests),
            "workflow_count": len(workflows),
            "finding_count": len(findings)
        },
        "structure": {
            "top_level_directories": sorted(directories),
            "documentation": documentation,
            "manifests": manifests,
            "workflows": workflows
        },
        "findings": findings
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read-only Repository Engineering Scanner"
    )

    parser.add_argument(
        "--root",
        default=".",
        help="Repository root directory"
    )

    parser.add_argument(
        "--config",
        default=None,
        help="Path to scanner JSON configuration"
    )

    parser.add_argument(
        "--output",
        default="reports/repository-scan.json",
        help="JSON report output path"
    )

    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="Return exit code 1 if findings exist"
    )

    args = parser.parse_args()

    try:
        root = Path(args.root).resolve()
        config_path = (
            Path(args.config).resolve()
            if args.config else None
        )

        config = load_config(config_path)
        report = analyze_repository(root, config)

        output = Path(args.output).resolve()

        if not output.is_relative_to(root):
            parser.error(
                "Output file must be inside repository root"
            )

        output.parent.mkdir(parents=True, exist_ok=True)

        output.write_text(
            json.dumps(
                report,
                indent=2,
                ensure_ascii=False
            ) + "\n",
            encoding="utf-8"
        )

        print(
            json.dumps(
                report["summary"],
                indent=2,
                ensure_ascii=False
            )
        )

        print(f"\nReport saved: {output}")

        if args.fail_on_findings and report["findings"]:
            return 1

        return 0

    except (OSError, ValueError, TypeError) as error:
        print(f"Scanner error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
