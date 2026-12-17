
import json

from pathlib import Path

from scripts.repository_scanner import (
    DEFAULT_CONFIG,
    analyze_repository,
    discover_files,
    load_config,
)


def test_discover_files(tmp_path: Path):
    (tmp_path / "app").mkdir()
    (tmp_path / ".git").mkdir()

    (tmp_path / "app" / "main.py").write_text(
        "print('hello')",
        encoding="utf-8"
    )

    (tmp_path / ".git" / "config").write_text(
        "internal",
        encoding="utf-8"
    )

    files = discover_files(tmp_path, DEFAULT_CONFIG)

    names = [file.name for file in files]

    assert "main.py" in names
    assert "config" not in names


def test_detect_missing_documentation(tmp_path: Path):
    (tmp_path / "README.md").write_text(
        "# Test",
        encoding="utf-8"
    )

    report = analyze_repository(
        tmp_path,
        DEFAULT_CONFIG
    )

    missing = [
        item["file"]
        for item in report["findings"]
        if item["type"] == "missing_documentation"
    ]

    assert "CONTRIBUTING.md" in missing
    assert "SECURITY.md" in missing


def test_detect_development_markers(tmp_path: Path):
    (tmp_path / "main.py").write_text(
        "# TODO: improve this function\n"
        "print('hello')\n",
        encoding="utf-8"
    )

    report = analyze_repository(
        tmp_path,
        DEFAULT_CONFIG
    )

    markers = [
        item for item in report["findings"]
        if item["type"] == "development_marker"
    ]

    assert any(
        item["marker"] == "TODO"
        for item in markers
    )


def test_detect_python_manifest(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text(
        "[project]\nname = 'demo'\n",
        encoding="utf-8"
    )

    report = analyze_repository(
        tmp_path,
        DEFAULT_CONFIG
    )

    assert "pyproject.toml" in report["structure"]["manifests"]


def test_load_custom_config(tmp_path: Path):
    config_file = tmp_path / "scanner.json"

    config_file.write_text(
        json.dumps({
            "max_file_size_mb": 20
        }),
        encoding="utf-8"
    )

    config = load_config(config_file)

    assert config["max_file_size_mb"] == 20
    assert "README.md" in config["required_docs"]


def test_empty_repository(tmp_path: Path):
    report = analyze_repository(
        tmp_path,
        DEFAULT_CONFIG
    )

    assert report["summary"]["total_files"] == 0
    assert report["summary"]["status"] == "PENDING"
