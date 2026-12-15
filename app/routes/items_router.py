# app/routes/items_router.py
from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.items import ItemCreate, ItemRead
from app.services.items import ItemService

router = APIRouter(prefix="/items", tags=["items"])


@router.post(
    "",  # matches /items exactly, so no 307 redirect from /items to /items/
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new item",
)
async def create_item(
    item: ItemCreate,
    session: AsyncSession = Depends(get_db),
):
    """Create a new item. Validates input via `ItemCreate` and returns `ItemRead`."""
    return await ItemService.create_item(session, item)


@router.get("/{item_id}", response_model=ItemRead, summary="Get item by ID")
async def read_item(
    item_id: int = Path(..., ge=1),
    session: AsyncSession = Depends(get_db),
):
    """Retrieve a single item by ID. Returns 404 if it does not exist."""
    item = await ItemService.get_item(session, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return item
