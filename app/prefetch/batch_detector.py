from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass(frozen=True)
class BatchCandidate:
    cache_key: str
    request_count: int


def detect_batch_candidates(request_log: List[str]) -> List[BatchCandidate]:
    counts: Dict[str, int] = {}
    for key in request_log:
        counts[key] = counts.get(key, 0) + 1

    candidates = []
    for cache_key, count in counts.items():
        if count >= 2:
            candidates.append(BatchCandidate(cache_key=cache_key, request_count=count))
    return candidates
