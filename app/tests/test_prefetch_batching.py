
## 📄 `tests/test_prefetch_batching.py`
```python
from app.prefetch.knowledge_cache import KnowledgeCache, CachedKnowledge
from app.prefetch.batch_detector import detect_batch_candidates


def test_repeated_request_is_detected():
    log = ["knowledge‑a", "knowledge‑b", "knowledge‑a", "knowledge‑a"]
    candidates = detect_batch_candidates(log)
    found = next(c for c in candidates if c.cache_key == "knowledge‑a")
    assert found.request_count == 3


def test_knowledge_cache_put_get():
    cache = KnowledgeCache()
    item = CachedKnowledge(
        cache_key="knowledge‑a",
        payload={"document": "pre‑fetched content"},
        expires_at="2026‑12‑20T00:00:00Z",
    )
    cache.put(item)
    assert cache.get("knowledge‑a") is not None
