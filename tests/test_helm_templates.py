from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml


def _find_chart_dir(subchart_name: str) -> Path:
    repo_root = Path(__file__).resolve().parents[1]
    candidates = [
        repo_root / "charts" / subchart_name,
        repo_root / "deploy" / "charts" / "payments-platform" / "charts" / subchart_name,
        repo_root / "k8s" / "payments-platform" / "charts" / subchart_name,
        repo_root / "app" / "k8s" / "charts" / subchart_name,
    ]
    for candidate in candidates:
        if (candidate / "templates").exists():
            return candidate
    pytest.skip(f"Subchart directory for '{subchart_name}' not found")


def test_api_subchart_template_files_exist_and_have_placeholders() -> None:
    api_dir = _find_chart_dir("api")
    templates_dir = api_dir / "templates"

    deployment_text = (templates_dir / "deployment.yaml").read_text(encoding="utf-8")
    service_text = (templates_dir / "service.yaml").read_text(encoding="utf-8")
    configmap_text = (templates_dir / "configmap.yaml").read_text(encoding="utf-8")
    secret_text = (templates_dir / "secret.yaml").read_text(encoding="utf-8")

    assert "kind: Deployment" in deployment_text
    assert "readinessProbe:" in deployment_text
    assert "livenessProbe:" in deployment_text
    assert "/api/v1/health" in deployment_text
    assert "terminationGracePeriodSeconds:" in deployment_text

    assert "kind: Service" in service_text
    assert "kind: ConfigMap" in configmap_text
    assert "kind: Secret" in secret_text


def test_skip_payment_subchart_template_files_exist() -> None:
    job_dir = _find_chart_dir("skip-payment")
    templates_dir = job_dir / "templates"

    cronjob_text = (templates_dir / "cronjob.yaml").read_text(encoding="utf-8")
    configmap_text = (templates_dir / "configmap.yaml").read_text(encoding="utf-8")
    secret_text = (templates_dir / "secret.yaml").read_text(encoding="utf-8")

    assert "kind: CronJob" in cronjob_text
    assert "schedule:" in cronjob_text
    assert "concurrencyPolicy:" in cronjob_text
    assert "kind: ConfigMap" in configmap_text
    assert "kind: Secret" in secret_text


def test_render_subcharts_with_helm_cli(tmp_path: Path) -> None:
    if shutil.which("helm") is None:
        pytest.skip("helm binary not installed in environment")

    api_dir = _find_chart_dir("api")
    job_dir = _find_chart_dir("skip-payment")

    for subchart in (api_dir, job_dir):
        if not (subchart / "Chart.yaml").exists():
            (subchart / "Chart.yaml").write_text(
                f"apiVersion: v2\nname: {subchart.name}\ntype: application\nversion: 0.1.0\nappVersion: '1.0.0'\n",
                encoding="utf-8",
            )

    api_values = tmp_path / "api-values.yaml"
    api_values.write_text(
        yaml.safe_dump(
            {
                "global": {
                    "appName": "FastAPI Boilerplate",
                    "secrets": {"databaseUrl": "postgresql+asyncpg://test:test@db:5432/app"},
                },
                "image": {"repository": "ghcr.io/zyntroai/fastapi-python-boilerplate", "tag": "1.0.0"},
            }
        ),
        encoding="utf-8",
    )

    api_rendered = subprocess.run(
        ["helm", "template", "test-rel", str(api_dir), "-f", str(api_values)],
        check=True,
        capture_output=True,
        text=True,
    )
    api_docs: list[dict[str, Any]] = [
        doc for doc in yaml.safe_load_all(api_rendered.stdout) if isinstance(doc, dict)
    ]
    api_kinds = {doc.get("kind") for doc in api_docs}
    assert {"Deployment", "Service", "ConfigMap", "Secret"}.issubset(api_kinds)

    job_rendered = subprocess.run(
        ["helm", "template", "test-rel", str(job_dir), "-f", str(api_values)],
        check=True,
        capture_output=True,
        text=True,
    )
    job_docs: list[dict[str, Any]] = [
        doc for doc in yaml.safe_load_all(job_rendered.stdout) if isinstance(doc, dict)
    ]
    job_kinds = {doc.get("kind") for doc in job_docs}
    assert {"CronJob", "ConfigMap", "Secret"}.issubset(job_kinds)
