"""Document scan, search, and delete endpoints.

Requires ``python-multipart`` for file uploads.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Path,
    Query,
    Request,
    Response,
    UploadFile,
    status,
)
from fastapi.concurrency import run_in_threadpool

from app.schemas.documents import ScanResponse, SearchHitOut, SearchResponse
from services.document_scanner import (
    DocumentParseError,
    UnsupportedDocumentError,
    scan_bytes,
)
from services.document_search import DocumentSearchIndex

MAX_UPLOAD_BYTES = 20 * 1024 * 1024
_READ_BLOCK = 256 * 1024

router = APIRouter(prefix="/documents", tags=["documents"])


def get_index(request: Request) -> DocumentSearchIndex:
    return request.app.state.document_index


IndexDep = Annotated[DocumentSearchIndex, Depends(get_index)]
DocIdPath = Annotated[str, Path(pattern=r"^[0-9a-f]{16}$")]


async def _read_capped(upload: UploadFile, limit: int = MAX_UPLOAD_BYTES) -> bytes:
    """Read the upload in blocks and reject it as soon as it passes the limit."""
    buf = bytearray()
    while block := await upload.read(_READ_BLOCK):
        buf += block
        if len(buf) > limit:
            raise HTTPException(
                status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                f"Upload exceeds {limit // (1024 * 1024)} MB",
            )
    return bytes(buf)


@router.post("", response_model=ScanResponse, status_code=status.HTTP_201_CREATED)
async def scan_document(file: Annotated[UploadFile, File()], index: IndexDep) -> ScanResponse:
    if not file.filename:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Missing filename")

    data = await _read_capped(file)

    try:
        doc = await run_in_threadpool(scan_bytes, file.filename, data)
    except UnsupportedDocumentError as exc:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, str(exc)) from exc
    except DocumentParseError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc

    inserted = await run_in_threadpool(index.add, doc)
    return ScanResponse(
        doc_id=doc.doc_id,
        filename=doc.filename,
        chunks_indexed=len(doc.chunks) if inserted else 0,
        char_count=doc.char_count,
        pages_without_text=doc.pages_without_text,
        duplicate=not inserted,
    )


@router.get("/search", response_model=SearchResponse)
async def search_documents(
    index: IndexDep,
    q: Annotated[str, Query(min_length=1, max_length=500)],
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
    offset: Annotated[int, Query(ge=0, le=10_000)] = 0,
) -> SearchResponse:
    hits = await run_in_threadpool(index.search, q, limit=limit, offset=offset)
    return SearchResponse(
        query=q,
        limit=limit,
        offset=offset,
        hits=[SearchHitOut.model_validate(hit, from_attributes=True) for hit in hits],
    )


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(doc_id: DocIdPath, index: IndexDep) -> Response:
    if not await run_in_threadpool(index.remove, doc_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
