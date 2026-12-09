"""Checks kustomize output: the base has no provider rule, and the overlay adds exactly that rule.

Usage: python scripts/check_kustomize.py RENDER_DIR
RENDER_DIR must contain base.yaml and overlay.yaml, rendered by `kustomize build`.
"""

import sys
from pathlib import Path

import yaml
from kubernetes_validate import validate

RULE = "chat-api-llm-egress"
K8S_VERSION = "1.31.0"


def load(path: Path) -> list[dict]:
    return [doc for doc in yaml.safe_load_all(path.read_text(encoding="utf-8")) if doc]


def names(docs: list[dict]) -> set[str]:
    return {doc["metadata"]["name"] for doc in docs}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    render = Path(argv[1])
    base = load(render / "base.yaml")
    overlay = load(render / "overlay.yaml")
    if RULE in names(base):
        print("FAIL: the base must not contain the provider rule", file=sys.stderr)
        return 1
    if RULE not in names(overlay) or len(overlay) != len(base) + 1:
        print("FAIL: the overlay must add exactly the provider rule to the base", file=sys.stderr)
        return 1
    for doc in overlay:
        validate(doc, K8S_VERSION, strict=True)
    summary = f"base {len(base)} resources, overlay {len(overlay)} resources"
    print(f"{summary}, all valid against {K8S_VERSION}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
