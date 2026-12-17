"""In-memory BM25 index over scanned document chunks.

A single process-wide instance is shared through ``app.state``. One lock guards
both reads and writes, so the index is safe to call from threadpool workers.

The index lives in process memory. Each replica or worker keeps its own copy,
so use this for single-process deployments or as a reference implementation.
Put the storage behind a repository interface before scaling out.
"""

from __future__ import annotations

import heapq
import math
import re
import threading
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from operator import itemgetter

from services.document_scanner import Chunk, ScannedDocument

Tokenizer = Callable[[str], list[str]]

_WORD = re.compile(r"\w+", re.UNICODE)
_SNIPPET_RADIUS = 80


def default_tokenize(text: str) -> list[str]:
    """Lowercase word tokens. Good for Latin-script text.

    Thai has no spaces between words, and Thai vowel marks are not matched by
    ``\\w``. For Thai content, pass a segmenter instead, for example
    ``pythainlp.tokenize.word_tokenize`` wrapped to return lowercase tokens.
    """
    return _WORD.findall(text.lower())


@dataclass(frozen=True, slots=True)
class SearchHit:
    doc_id: str
    filename: str
    chunk_index: int
    page: int | None
    score: float
    snippet: str


def _snippet(text: str, terms: set[str]) -> str:
    lower = text.lower()
    positions = [pos for term in terms if (pos := lower.find(term)) != -1]

    if not positions:
        head = text[: 2 * _SNIPPET_RADIUS].strip()
        return head + ("…" if len(text) > len(head) else "")

    center = min(positions)
    start = max(0, center - _SNIPPET_RADIUS)
    end = min(len(text), center + _SNIPPET_RADIUS)
    prefix = "…" if start > 0 else ""
    suffix = "…" if end < len(text) else ""
    return f"{prefix}{text[start:end].strip()}{suffix}"


class DocumentSearchIndex:
    def __init__(
        self,
        tokenize: Tokenizer = default_tokenize,
        *,
        k1: float = 1.5,
        b: float = 0.75,
    ) -> None:
        self._tokenize = tokenize
        self._k1 = k1
        self._b = b
        self._lock = threading.RLock()

        self._chunks: dict[str, Chunk] = {}  # chunk key -> chunk
        self._tf: dict[str, Counter[str]] = {}  # chunk key -> term frequencies
        self._length: dict[str, int] = {}  # chunk key -> token count
        self._postings: defaultdict[str, set[str]] = defaultdict(set)  # term -> chunk keys
        self._doc_chunks: dict[str, list[str]] = {}  # doc_id -> chunk keys
        self._doc_names: dict[str, str] = {}  # doc_id -> filename
        self._total_length = 0

    # ------------------------------------------------------------------ writes

    def add(self, doc: ScannedDocument) -> bool:
        """Index a document. Returns False if this content is already indexed."""
        with self._lock:
            if doc.doc_id in self._doc_names:
                return False

            keys: list[str] = []
            for chunk in doc.chunks:
                key = f"{chunk.doc_id}:{chunk.index}"
                tokens = self._tokenize(chunk.text)
                tf = Counter(tokens)

                self._chunks[key] = chunk
                self._tf[key] = tf
                self._length[key] = len(tokens)
                self._total_length += len(tokens)
                for term in tf:
                    self._postings[term].add(key)
                keys.append(key)

            self._doc_chunks[doc.doc_id] = keys
            self._doc_names[doc.doc_id] = doc.filename
            return True

    def remove(self, doc_id: str) -> bool:
        with self._lock:
            keys = self._doc_chunks.pop(doc_id, None)
            if keys is None:
                return False

            for key in keys:
                tf = self._tf.pop(key)
                for term in tf:
                    postings = self._postings[term]
                    postings.discard(key)
                    if not postings:
                        del self._postings[term]
                self._total_length -= self._length.pop(key)
                del self._chunks[key]

            del self._doc_names[doc_id]
            return True

    # ------------------------------------------------------------------- reads

    def search(self, query: str, *, limit: int = 10, offset: int = 0) -> list[SearchHit]:
        terms = set(self._tokenize(query))
        if not terms:
            return []

        with self._lock:
            n = len(self._chunks)
            if n == 0:
                return []

            avgdl = self._total_length / n
            k1, b = self._k1, self._b
            scores: defaultdict[str, float] = defaultdict(float)

            # Only chunks that contain a query term are touched, so cost scales
            # with postings size, not with the whole corpus.
            for term in terms:
                postings = self._postings.get(term)
                if not postings:
                    continue
                df = len(postings)
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                for key in postings:
                    tf = self._tf[key][term]
                    norm = tf + k1 * (1 - b + b * self._length[key] / avgdl)
                    scores[key] += idf * tf * (k1 + 1) / norm

            if not scores:
                return []

            top = heapq.nlargest(offset + limit, scores.items(), key=itemgetter(1))[offset:]
            return [self._hit(key, score, terms) for key, score in top]

    def stats(self) -> dict[str, int]:
        with self._lock:
            return {
                "documents": len(self._doc_names),
                "chunks": len(self._chunks),
                "terms": len(self._postings),
            }

    # ----------------------------------------------------------------- helpers

    def _hit(self, key: str, score: float, terms: set[str]) -> SearchHit:
        chunk = self._chunks[key]
        return SearchHit(
            doc_id=chunk.doc_id,
            filename=self._doc_names[chunk.doc_id],
            chunk_index=chunk.index,
            page=chunk.page,
            score=round(score, 4),
            snippet=_snippet(chunk.text, terms),
        )
