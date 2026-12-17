from __future__ import annotations
import hashlib
from dataclasses import dataclass
from typing import Dict, Any, List


@dataclass(frozen=True)
class MerkleLeaf:
    leaf_id: str
    content_hash: str


@dataclass(frozen=True)
class MerkleManifest:
    manifest_id: str
    root_hash: str
    leaves: List[MerkleLeaf]


def sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def build_merkle_manifest(leaf_contents: Dict[str, Dict[str, Any]]) -> MerkleManifest:
    leaves: List[MerkleLeaf] = []
    hashes: List[str] = []

    for leaf_id, content in leaf_contents.items():
        canonical = str(content).encode("utf-8")
        h = sha256(canonical)
        leaves.append(MerkleLeaf(leaf_id=leaf_id, content_hash=h))
        hashes.append(h)

    while len(hashes) > 1:
        next_hashes = []
        for i in range(0, len(hashes), 2):
            a = hashes[i]
            b = hashes[i + 1] if i + 1 < len(hashes) else a
            combined = sha256((a + b).encode("utf-8"))
            next_hashes.append(combined)
        hashes = next_hashes

    return MerkleManifest(
        manifest_id=str(hash(str(leaf_contents))),
        root_hash=hashes[0],
        leaves=leaves,
    )
