"""Checks the Kubernetes manifests against the schema, and against the app they deploy.

The schema check runs offline with kubernetes-validate. The sync checks catch drift: a probe
path that the app no longer serves, a ConfigMap key that is not a setting, or a pod that runs
as a different uid than the image.
"""

import re
from pathlib import Path
from typing import Any

import pytest
import yaml
from app.core.config import Settings
from app.main import create_app
from kubernetes_validate import validate
from kubernetes_validate.utils import ValidationError

ROOT = Path(__file__).resolve().parents[1]
KIT_ROOT = Path(__file__).resolve().parents[3]  # the README with the kubectl commands
K8S = ROOT / "k8s"
K8S_VERSION = "1.31.0"
MANIFESTS = sorted(p.name for p in K8S.glob("*.yaml") if p.name != "kustomization.yaml")


def _documents(name: str) -> list[dict[str, Any]]:
    with (K8S / name).open(encoding="utf-8") as fh:
        return [doc for doc in yaml.safe_load_all(fh) if doc is not None]


def _find(kind: str, name: str | None = None) -> dict[str, Any]:
    for name_file in MANIFESTS:
        for doc in _documents(name_file):
            if doc["kind"] == kind and (name is None or doc["metadata"]["name"] == name):
                return doc
    raise AssertionError(f"no {kind} {name or ''} in k8s/")


def _api_container() -> dict[str, Any]:
    return _find("Deployment", "chat-api")["spec"]["template"]["spec"]["containers"][0]


@pytest.mark.parametrize("name", MANIFESTS)
def test_every_resource_matches_the_kubernetes_schema(name: str) -> None:
    for doc in _documents(name):
        validate(doc, K8S_VERSION, strict=True)


def test_the_validator_rejects_a_wrong_field_type() -> None:
    deployment = _find("Deployment", "chat-api")
    deployment["spec"]["replicas"] = "two"
    with pytest.raises(ValidationError):
        validate(deployment, K8S_VERSION, strict=True)


def test_kustomization_lists_only_files_that_exist() -> None:
    kustomization = yaml.safe_load((K8S / "kustomization.yaml").read_text(encoding="utf-8"))
    for resource in kustomization["resources"]:
        assert (K8S / resource).is_file(), resource


def test_probes_use_endpoints_the_app_serves() -> None:
    # The OpenAPI paths are what clients actually call, and they survive router changes.
    served = set(create_app().openapi()["paths"])
    container = _api_container()
    for probe in ("startupProbe", "readinessProbe", "livenessProbe"):
        assert container[probe]["httpGet"]["path"] in served, probe


def test_configmap_and_secret_keys_are_real_settings() -> None:
    fields = set(Settings.model_fields)
    for key in _find("ConfigMap", "chat-config")["data"]:
        assert key.lower() in fields, key
    readme = (KIT_ROOT / "README.md").read_text(encoding="utf-8")
    for key in ("API_KEY", "TICKET_SECRET", "REDIS_URL"):
        assert key.lower() in fields, key
        assert f"--from-literal={key}=" in readme, key


def test_pods_reference_the_config_and_secret_the_readme_creates() -> None:
    env_from = {
        list(source.keys())[0]: list(source.values())[0]["name"]
        for source in _api_container()["envFrom"]
    }
    assert env_from["configMapRef"] == _find("ConfigMap", "chat-config")["metadata"]["name"]
    assert env_from["secretRef"] == "chat-secrets"
    readme = (KIT_ROOT / "README.md").read_text(encoding="utf-8")
    assert "kubectl create secret generic chat-secrets" in readme


def test_image_user_matches_the_pod_security_context() -> None:
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    match = re.search(r"^USER (\d+):(\d+)$", dockerfile, re.MULTILINE)
    assert match is not None, "Dockerfile must set a numeric USER"
    pod = _find("Deployment", "chat-api")["spec"]["template"]["spec"]
    assert int(match.group(1)) == pod["securityContext"]["runAsUser"] == 10001


def test_service_target_port_names_a_container_port() -> None:
    container = _api_container()
    port_names = {port["name"] for port in container["ports"]}
    service = _find("Service", "chat-api")
    assert service["spec"]["ports"][0]["targetPort"] in port_names


def test_network_policy_selects_the_redis_pods() -> None:
    policy = _find("NetworkPolicy", "chat-redis-from-api")
    redis_labels = _find("Deployment", "chat-redis")["spec"]["template"]["metadata"]["labels"]
    for key, value in policy["spec"]["podSelector"]["matchLabels"].items():
        assert redis_labels[key] == value


def test_ingress_routes_only_public_prefixes() -> None:
    prefixes = [p["path"] for p in _find("Ingress")["spec"]["rules"][0]["http"]["paths"]]
    assert "/" not in prefixes
    for internal in ("/metrics", "/docs", "/openapi.json"):
        assert not any(internal.startswith(prefix) for prefix in prefixes), internal


def test_hpa_scales_the_api_deployment_on_the_metric_the_app_exports() -> None:
    from app.metrics import SUBSCRIBERS_METRIC

    hpa = _find("HorizontalPodAutoscaler", "chat-api")
    assert hpa["spec"]["scaleTargetRef"] == {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "name": "chat-api",
    }
    pod_metrics = [
        m["pods"]["metric"]["name"] for m in hpa["spec"]["metrics"] if m["type"] == "Pods"
    ]
    assert pod_metrics == [SUBSCRIBERS_METRIC]


def test_the_deployment_leaves_the_replica_count_to_the_hpa() -> None:
    assert "replicas" not in _find("Deployment", "chat-api")["spec"]


def test_monitoring_configs_use_the_exported_metric_and_pod_labels() -> None:
    from app.metrics import SUBSCRIBERS_METRIC

    monitoring = K8S / "monitoring"
    adapter = yaml.safe_load(
        (monitoring / "prometheus-adapter-values.yaml").read_text(encoding="utf-8")
    )
    rules = adapter["rules"]["custom"]
    assert any(SUBSCRIBERS_METRIC in rule["seriesQuery"] for rule in rules)
    assert all(rule["resources"]["overrides"]["pod"]["resource"] == "pod" for rule in rules)

    scrape = yaml.safe_load((monitoring / "scrape-config.yaml").read_text(encoding="utf-8"))
    targets = {rel.get("target_label") for rel in scrape["scrape_configs"][0]["relabel_configs"]}
    assert {"namespace", "pod", "__address__"} <= targets


def _api_policy() -> dict[str, Any]:
    return _find("NetworkPolicy", "chat-api-ingress")


def test_api_policy_selects_the_api_pods() -> None:
    policy = _api_policy()
    pod_labels = _find("Deployment", "chat-api")["spec"]["template"]["metadata"]["labels"]
    for key, value in policy["spec"]["podSelector"]["matchLabels"].items():
        assert pod_labels[key] == value


def test_api_policy_admits_only_the_ingress_and_monitoring_namespaces() -> None:
    rules = _api_policy()["spec"]["ingress"]
    sources = [src for rule in rules for src in rule["from"]]
    assert sources, "an empty from list would admit every source"
    names = set()
    for src in sources:
        assert "namespaceSelector" in src, src
        names.add(src["namespaceSelector"]["matchLabels"]["kubernetes.io/metadata.name"])
    assert names == {"ingress-nginx", "monitoring"}


def test_api_policy_allows_only_the_app_port() -> None:
    container = _api_container()
    app_port = next(p["containerPort"] for p in container["ports"] if p["name"] == "http")
    ports = [p for rule in _api_policy()["spec"]["ingress"] for p in rule["ports"]]
    assert ports == [{"protocol": "TCP", "port": app_port}]


def test_redis_policy_admits_only_the_api_pods() -> None:
    policy = next(
        doc
        for name in MANIFESTS
        for doc in _documents(name)
        if doc["kind"] == "NetworkPolicy" and doc["metadata"]["name"] == "chat-redis-from-api"
    )
    sources = [src for rule in policy["spec"]["ingress"] for src in rule["from"]]
    assert sources and all("podSelector" in src for src in sources)
    assert {src["podSelector"]["matchLabels"]["app.kubernetes.io/name"] for src in sources} == {
        "chat-api"
    }


def _egress_policy() -> dict[str, Any]:
    return _find("NetworkPolicy", "chat-api-egress")


def test_egress_policy_selects_the_api_pods_and_is_egress_only() -> None:
    policy = _egress_policy()
    assert policy["spec"]["policyTypes"] == ["Egress"]
    pod_labels = _find("Deployment", "chat-api")["spec"]["template"]["metadata"]["labels"]
    for key, value in policy["spec"]["podSelector"]["matchLabels"].items():
        assert pod_labels[key] == value


def test_every_egress_destination_is_a_named_pod_set_not_an_open_range() -> None:
    for rule in _egress_policy()["spec"]["egress"]:
        assert rule.get("to"), "an egress rule without a destination allows everything"
        for dest in rule["to"]:
            assert "ipBlock" not in dest, "use pod or namespace selectors, not IP ranges"
            assert "podSelector" in dest or "namespaceSelector" in dest, dest


def test_egress_allows_only_redis_and_dns() -> None:
    allowed: set[tuple[str, str, int]] = set()
    for rule in _egress_policy()["spec"]["egress"]:
        dest = rule["to"][0]
        target = (
            dest.get("podSelector", {}).get("matchLabels", {}).get("app.kubernetes.io/name")
            or dest.get("podSelector", {}).get("matchLabels", {}).get("k8s-app")
            or dest["namespaceSelector"]["matchLabels"]["kubernetes.io/metadata.name"]
        )
        for port in rule["ports"]:
            allowed.add((target, port["protocol"], port["port"]))
    assert allowed == {
        ("chat-redis", "TCP", 6379),
        ("kube-dns", "UDP", 53),
        ("kube-dns", "TCP", 53),
    }
    dns_rule = _egress_policy()["spec"]["egress"][1]["to"][0]
    assert (
        dns_rule["namespaceSelector"]["matchLabels"]["kubernetes.io/metadata.name"] == "kube-system"
    )


def test_redis_destination_matches_the_redis_deployment_and_service() -> None:
    redis_labels = _find("Deployment", "chat-redis")["spec"]["template"]["metadata"]["labels"]
    dest = _egress_policy()["spec"]["egress"][0]["to"][0]["podSelector"]["matchLabels"]
    assert redis_labels["app.kubernetes.io/name"] == dest["app.kubernetes.io/name"]
    service_port = _find("Service", "chat-redis")["spec"]["ports"][0]["port"]
    redis_port = next(
        rule["ports"][0]["port"]
        for rule in _egress_policy()["spec"]["egress"]
        if "app.kubernetes.io/name" in rule["to"][0].get("podSelector", {}).get("matchLabels", {})
    )
    assert redis_port == service_port == 6379
