# reranker.py
from sentence_transformers import CrossEncoder
from typing import List, Tuple
import numpy as np

# โหลดครั้งเดียวตอน startup
_reranker: CrossEncoder | None = None


def load_reranker(model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
    """โหลด cross-encoder เข้า memory"""
    global _reranker
    _reranker = CrossEncoder(model_name, max_length=512)
    return _reranker


def rerank(
    query: str,
    docs: List[dict],
    text_field: str = "en",
    top_k: int = 3,
) -> List[Tuple[float, dict]]:
    """
    จัดอันดับ docs ใหม่ด้วย cross-encoder
    คืน [(score, doc), ...] เรียงจากมากไปน้อย
    """
    if not _reranker:
        raise RuntimeError("Reranker not loaded. Call load_reranker() first.")

    if not docs:
        return []

    # สร้าง (query, doc_text) pairs
    pairs = [
        (query, d["text"][text_field] if isinstance(d["text"], dict) else d["text"])
        for d in docs
    ]

    # ทำนาย score พร้อมกัน (batch)
    scores = _reranker.predict(pairs)

    # เรียงใหม่
    ranked = sorted(zip(scores, docs), key=lambda x: x[0], reverse=True)

    return [(float(s), d) for s, d in ranked[:top_k]]