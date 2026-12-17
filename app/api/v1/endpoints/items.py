# app/api/v1/endpoints/items.py
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import CurrentPrincipal, SessionDep, require_roles
from app.schemas.item import ItemCreate, ItemPage, ItemResponse, ItemUpdate
from app.services.item_service import ItemService

router = APIRouter(prefix="/items", tags=["items"])

LimitQuery = Annotated[int, Query(ge=1, le=100)]
OffsetQuery = Annotated[int, Query(ge=0)]


def get_item_service(principal: CurrentPrincipal, session: SessionDep) -> ItemService:
    # tenant and actor come from the verified token, never from request headers or the body
    return ItemService(session, tenant_id=principal.tenant_id, actor_id=principal.user_id)


ItemServiceDep = Annotated[ItemService, Depends(get_item_service)]


@router.post("", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(payload: ItemCreate, service: ItemServiceDep) -> ItemResponse:
    return ItemResponse.model_validate(await service.create(payload))


@router.get("", response_model=ItemPage)
async def list_items(service: ItemServiceDep, limit: LimitQuery = 20, offset: OffsetQuery = 0) -> ItemPage:
    return await service.list_items(limit=limit, offset=offset)


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int, service: ItemServiceDep) -> ItemResponse:
    return ItemResponse.model_validate(await service.get(item_id))


@router.patch("/{item_id}", response_model=ItemResponse)
async def update_item(item_id: int, payload: ItemUpdate, service: ItemServiceDep) -> ItemResponse:
    return ItemResponse.model_validate(await service.update(item_id, payload))


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("admin"))],
)
async def delete_item(item_id: int, service: ItemServiceDep) -> None:
    await service.delete(item_id)
