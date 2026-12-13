from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass(frozen=True)
class CachedKnowledge:
    cache_key: str
    payload: Dict[str, Any]
    expires_at: str


class KnowledgeCache:
    def __init__(self):
        self.store: Dict[str, CachedKnowledge] = {}

    def put(self, item: CachedKnowledge):
        self.store[item.cache_key] = item

    def get(self, cache_key: str) -> Optional[CachedKnowledge]:
        return self.store.get(cache_key)
