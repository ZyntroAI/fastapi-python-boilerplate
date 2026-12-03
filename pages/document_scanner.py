"""Parse uploaded documents into normalized, overlapping text chunks.

Pure and synchronous on purpose. Call it from async code through
``fastapi.concurrency.run_in_threadpool`` so PDF parsing never blocks the
event loop.
"""

from __future__ import annotations

import hashlib
import io
import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

SUPPORTED_SUFFIXES = frozenset({".pdf", ".txt", ".md"})
DEFAULT_CHUNK_CHARS = 1_200
DEFAULT_CHUNK_OVERLAP = 150

_BLANK_RUN = re.compile(r"[ \t\u00a0]+")


class DocumentError(ValueError):
    """Base class for document-processing failures."""


class UnsupportedDocumentError(DocumentError):
    """The file extension is not supported."""


class DocumentParseError(DocumentError):
    """The file type is supported but its content could not be read."""


@dataclass(frozen=True, slots=True)
class Chunk:
    doc_id: str
    index: int
    text: str
    page: int | None


@dataclass(slots=True)
class ScannedDocument:
    doc_id: str
    filename: str
    chunks: list[Chunk] = field(default_factory=list)
    char_count: int = 0
    pages_without_text: list[int] = field(default_factory=list)


def _extract_pages(filename: str, data: bytes) -> list[tuple[int | None, str]]:
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise UnsupportedDocumentError(f"Unsupported file type: {suffix or '(none)'}")

    if suffix == ".pdf":
        try:
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                reader.decrypt("")  # only works for PDFs without an open password
            return [
                (number, page.extract_text() or "")
                for number, page in enumerate(reader.pages, start=1)
            ]
        except PdfReadError as exc:
            raise DocumentParseError(f"Could not read PDF: {exc}") from exc

    # .txt / .md: treat the whole file as a single "page"
    return [(None, data.decode("utf-8", errors="replace"))]


def _normalize(text: str) -> str:
    lines = (_BLANK_RUN.sub(" ", line).strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def _windows(text: str, size: int, overlap: int) -> Iterator[str]:
    """Yield fixed-size windows that prefer to break on whitespace."""
    if not 0 <= overlap < size:
        raise ValueError("require 0 <= overlap < size")

    n = len(text)
    start = 0
    while start < n:
        end = min(start + size, n)
        if end < n:
            # Look for a clean break in the back half of the window so words
            # are not split. Thai has no spaces, so this falls back to a hard cut.
            lo = start + size // 2
            cut = max(text.rfind("\n", lo, end), text.rfind(" ", lo, end))
            if cut != -1:
                end = cut
        piece = text[start:end].strip()
        if piece:
            yield piece
        if end >= n:
            break
        start = max(end - overlap, start + 1)


def scan_bytes(
    filename: str,
    data: bytes,
    *,
    chunk_size: int = DEFAULT_CHUNK_CHARS,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> ScannedDocument:
    """Parse raw file bytes into a ``ScannedDocument``.

    ``doc_id`` is a content hash, so uploading identical bytes twice yields the
    same id, which lets the index deduplicate without a database lookup.
    """
    doc_id = hashlib.sha256(data).hexdigest()[:16]
    doc = ScannedDocument(doc_id=doc_id, filename=filename)

    index = 0
    for page_number, raw in _extract_pages(filename, data):
        text = _normalize(raw)
        if page_number is not None and not text:
            # Scanned or image-only page. Track it so the caller can warn or
            # route it to an OCR step.
            doc.pages_without_text.append(page_number)
        doc.char_count += len(text)
        for piece in _windows(text, chunk_size, overlap):
            doc.chunks.append(Chunk(doc_id=doc_id, index=index, text=piece, page=page_number))
            index += 1

    return doc
