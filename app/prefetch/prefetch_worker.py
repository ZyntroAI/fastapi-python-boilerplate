from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any
from app.prefetch.knowledge_cache import KnowledgeCache
from app.prefetch.batch_detector import BatchCandidate


@dataclass(frozen=True)
class PrefetchResult:
    cache_key: str
    fetched: bool
