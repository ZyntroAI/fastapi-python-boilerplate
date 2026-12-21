
import subprocess
from pathlib import Path

import pytest


SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "scripts"
    / "supply-chain"
    / "validate_action_pins.sh"
)

VALID_SHA = "a" * 40


@pytest.fixture
def workflow_dir(tmp_path):
    directory = tmp_path / ".github" / "workflows"
    directory.mkdir(parents=True)
    return directory


def run_validator(workflow_dir):
    return subprocess.run(
        ["bash", str(SCRIPT),],
        cwd=workflow_dir.parents[1],
        capture_output=True,
        text=True,
    )


def test_accepts_sha_pinned_action(workflow_dir):
    (workflow_dir / "ci.yml").write_text(
        f"steps:\n"
        f"  - uses: actions/checkout@{VALID_SHA}\n"
    )

    result = run_validator(workflow_dir)

    assert result.returncode == 0
    assert "PASS:" in result.stdout


def test_rejects_version_tag(workflow_dir):
    (workflow_dir / "ci.yml").write_text(
        "steps:\n"
        "  - uses: actions/checkout@v4\n"
    )

    result = run_validator(workflow_dir)

    assert result.returncode != 0
    assert "40-character commit SHA" in result.stdout


def test_rejects_mutable_trivy_reference(workflow_dir):
    (workflow_dir / "security.yml").write_text(
        "steps:\n"
        "  - uses: aquasecurity/trivy-action@master\n"
    )

    result = run_validator(workflow_dir)

    assert result.returncode != 0
    assert "40-character commit SHA" in result.stdout


def test_accepts_local_action(workflow_dir):
    (workflow_dir / "ci.yml").write_text(
        "steps:\n"
        "  - uses: ./.github/actions/custom\n"
    )

    result = run_validator(workflow_dir)

    assert result.returncode == 0


def test_rejects_unpinned_docker_action(workflow_dir):
    (workflow_dir / "ci.yml").write_text(
        "steps:\n"
        "  - uses: docker://example/security:latest\n"
    )

    result = run_validator(workflow_dir)

    assert result.returncode != 0
    assert "must use a digest" in result.stdout


def test_accepts_digest_pinned_docker_action(workflow_dir):
    (workflow_dir / "ci.yml").write_text(
        "steps:\n"
        "  - uses: docker://example/security@sha256:"
        + "a" * 64
        + "\n"
    )

    result = run_validator(workflow_dir)

    assert result.returncode == 0
