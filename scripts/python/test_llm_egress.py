"""The optional LLM provider egress: narrow by construction, and rendered by real kustomize.

The rule lives outside the base, so a default install adds no provider path. The overlay
replaces its placeholder range by JSON patch. These tests check the rule's shape, the patch,
and the rendered output. The kustomize tests run only when the binary is on PATH.
"""

import ipaddress
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml
from kubernetes_validate import validate

ROOT = Path(__file__).resolve().parents[1]
K8S = ROOT / "k8s"
OPTIONAL = ROOT / "deploy" / "optional" / "llm-egress" / "networkpolicy.yaml"
OVERLAY = ROOT / "deploy" / "overlays" / "llm-provider" / "kustomization.yaml"
K8S_VERSION = "1.31.0"
KUSTOMIZE = shutil.which("kustomize")
RULE_NAME = "chat-api-llm-egress"


def _policy() -> dict[str, Any]:
    return yaml.safe_load(OPTIONAL.read_text(encoding="utf-8"))


def _replace(doc: dict[str, Any], path: str, value: Any) -> None:
    """Applies one JSON-patch `replace` op. Lists are indexed by number."""
    keys = path.strip("/").split("/")
    node: Any = doc
    for key in keys[:-1]:
        node = node[int(key)] if isinstance(node, list) else node[key]
    last = keys[-1]
    if isinstance(node, list):
        node[int(last)] = value
    else:
        if last not in node:
            raise KeyError(path)
        node[last] = value


def _build(path: Path) -> list[dict[str, Any]]:
    result = subprocess.run(
        [KUSTOMIZE, "build", str(path)], check=True, capture_output=True, text=True
    )
    return [doc for doc in yaml.safe_load_all(result.stdout) if doc]


def test_provider_rule_allows_https_to_one_ip_block_only() -> None:
    policy = _policy()
    assert policy["spec"]["policyTypes"] == ["Egress"]
    rules = policy["spec"]["egress"]
    assert len(rules) == 1
    (destination,) = rules[0]["to"]
    assert set(destination) == {"ipBlock"}
    assert rules[0]["ports"] == [{"protocol": "TCP", "port": 443}]


def test_provider_rule_applies_only_to_the_api_pods() -> None:
    assert _policy()["spec"]["podSelector"]["matchLabels"] == {"app.kubernetes.io/name": "chat-api"}


def test_placeholder_range_is_the_documentation_range() -> None:
    cidr = ipaddress.ip_network(_policy()["spec"]["egress"][0]["to"][0]["ipBlock"]["cidr"])
    assert cidr == ipaddress.ip_network("203.0.113.0/24")


def test_the_base_does_not_contain_the_provider_rule() -> None:
    for path in K8S.glob("*.yaml"):
        for doc in yaml.safe_load_all(path.read_text(encoding="utf-8")):
            if doc and doc.get("kind") != "Kustomization":
                assert doc["metadata"]["name"] != RULE_NAME, path.name


def test_overlay_patch_sets_a_range_that_is_not_broad() -> None:
    overlay = yaml.safe_load(OVERLAY.read_text(encoding="utf-8"))
    (patch_entry,) = overlay["patches"]
    assert patch_entry["target"] == {"kind": "NetworkPolicy", "name": RULE_NAME}
    doc = _policy()
    for op in yaml.safe_load(patch_entry["patch"]):
        assert op["op"] == "replace"
        _replace(doc, op["path"], op["value"])
    cidr = ipaddress.ip_network(doc["spec"]["egress"][0]["to"][0]["ipBlock"]["cidr"])
    assert cidr.prefixlen >= 16, "a range shorter than /16 is too broad to be a provider range"
    assert cidr != ipaddress.ip_network("0.0.0.0/0")
    validate(doc, K8S_VERSION, strict=True)


@pytest.mark.skipif(KUSTOMIZE is None, reason="kustomize is not installed")
def test_base_renders_without_the_provider_rule() -> None:
    base = _build(K8S)
    assert RULE_NAME not in {doc["metadata"]["name"] for doc in base}


@pytest.mark.skipif(KUSTOMIZE is None, reason="kustomize is not installed")
def test_overlay_renders_the_provider_rule_and_every_resource_validates() -> None:
    base = _build(K8S)
    overlay = _build(OVERLAY.parent)
    assert len(overlay) == len(base) + 1
    rule = next(doc for doc in overlay if doc["metadata"]["name"] == RULE_NAME)
    assert rule["spec"]["egress"][0]["to"][0]["ipBlock"]["cidr"] == "198.51.100.0/24"
    for doc in overlay:
        validate(doc, K8S_VERSION, strict=True)
