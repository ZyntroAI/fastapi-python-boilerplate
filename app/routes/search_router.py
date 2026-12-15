# app/routes/search_router.py
import logging
import threading
import time
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status

from app.services.search_service import SearchService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/search", tags=["search"])

STATS_TTL_SECONDS = 30.0
_stats_lock = threading.Lock()
_stats_cache: dict[str, Any] = {"value": None, "expires_at": 0.0}


def get_search_service(request: Request) -> SearchService:
    """Shared instance created once in the lifespan, not per request."""
    return request.app.state.search_service


@router.get("", summary="Run a search query")
def search(
    q: str = Query(..., min_length=2, max_length=256, description="Search query string"),
    service: SearchService = Depends(get_search_service),
):
    """
    Perform a search against the backend service.
    - `q` must be 2 to 256 characters.
    - Returns a list of matching results.
    """
    try:
        return service.query(q)
    except Exception:
        logger.exception("Search query failed")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Search failed")


@router.get("/stats", summary="Get search statistics")
def stats(service: SearchService = Depends(get_search_service)):
    """Aggregated search statistics, cached per process for STATS_TTL_SECONDS."""
    with _stats_lock:  # single-flight: concurrent callers wait instead of recomputing
        if _stats_cache["value"] is not None and time.monotonic() < _stats_cache["expires_at"]:
            return _stats_cache["value"]
        try:
            value = service.stats()
        except Exception:
            logger.exception("Stats retrieval failed")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Stats retrieval failed",
            )
        _stats_cache["value"] = value
        _stats_cache["expires_at"] = time.monotonic() + STATS_TTL_SECONDS
        return value
