from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml


def _load_yaml(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _find_values_file() -> Path:
    repo_root = Path(__file__).resolve().parents[1]
    candidates = [
        repo_root / "values.yaml",
        repo_root / "deploy" / "charts" / "payments-platform" / "values.yaml",
        repo_root / "k8s" / "payments-platform" / "values.yaml",
        repo_root / "app" / "k8s" / "values.yaml",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    pytest.skip("values.yaml not found in standard umbrella chart locations")


def test_umbrella_values_structure_and_components() -> None:
    values_path = _find_values_file()
    values = _load_yaml(values_path)

    assert "global" in values
    assert "api" in values
    assert "skipPayment" in values
    assert "postgres" in values

    assert values["api"]["enabled"] is True
    assert values["skipPayment"]["enabled"] is True
    assert values["postgres"]["enabled"] is True


def test_api_probes_and_graceful_shutdown_settings() -> None:
    values_path = _find_values_file()
    values = _load_yaml(values_path)

    api_cfg = values["api"]
    probes = api_cfg.get("probes") or {}
    readiness = probes.get("readiness") or {}
    liveness = probes.get("liveness") or {}

    assert readiness.get("path") == "/api/v1/health"
    assert liveness.get("path") == "/api/v1/health"
    assert int(api_cfg.get("terminationGracePeriodSeconds", 0)) >= 15


def test_skip_payment_cronjob_defaults() -> None:
    values_path = _find_values_file()
    values = _load_yaml(values_path)

    job_cfg = values["skipPayment"]
    assert isinstance(job_cfg.get("schedule"), str) and job_cfg["schedule"].strip()
    assert job_cfg.get("concurrencyPolicy") in {"Allow", "Forbid", "Replace"}
    assert isinstance(job_cfg.get("command"), list) and len(job_cfg["command"]) > 0


def test_values_does_not_contain_hardcoded_secrets() -> None:
    values_path = _find_values_file()
    values = _load_yaml(values_path)

    secrets = ((values.get("global") or {}).get("secrets") or {})
    for sensitive_key in ("databaseUrl", "slackBotToken", "webhookSigningSecret"):
        val = str(secrets.get(sensitive_key) or "").strip()
        assert val == "", f"Hardcoded secret value found in values.yaml for '{sensitive_key}'"
