# app/services/item_service.py
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError

from app.core.exceptions import ConflictError, NotFoundError
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemPage, ItemResponse, ItemUpdate

_DUPLICATE_NAME = "An item with this name already exists"
_STALE_VERSION = "Item was modified by another request; reload and retry"


class ItemService:
    """Every query is scoped to tenant_id. Another tenant's row looks exactly like a missing row."""

    def __init__(self, session: AsyncSession, *, tenant_id: str, actor_id: int) -> None:
        self._session = session
        self._tenant_id = tenant_id
        self._actor_id = actor_id

    async def _get_or_404(self, item_id: int) -> Item:
        stmt = select(Item).where(Item.id == item_id, Item.tenant_id == self._tenant_id)
        item = await self._session.scalar(stmt)
        if item is None:
            raise NotFoundError("Item not found")
        return item

    async def _name_taken(self, name: str, *, excluding_id: int | None = None) -> bool:
        stmt = select(Item.id).where(Item.tenant_id == self._tenant_id, Item.name == name)
        if excluding_id is not None:
            stmt = stmt.where(Item.id != excluding_id)
        return await self._session.scalar(stmt) is not None

    async def create(self, data: ItemCreate) -> Item:
        if await self._name_taken(data.name):
            raise ConflictError(_DUPLICATE_NAME)

        item = Item(
            tenant_id=self._tenant_id,
            name=data.name,
            description=data.description,
            price=data.price,
            created_by_user_id=self._actor_id,
        )
        self._session.add(item)
        try:
            await self._session.commit()
        except IntegrityError as exc:  # lost a race with a concurrent insert of the same name
            await self._session.rollback()
            raise ConflictError(_DUPLICATE_NAME) from exc
        await self._session.refresh(item)  # loads server defaults: id, created_at, version
        return item

    async def get(self, item_id: int) -> Item:
        return await self._get_or_404(item_id)

    async def list_items(self, *, limit: int, offset: int) -> ItemPage:
        scoped = select(Item).where(Item.tenant_id == self._tenant_id)
        total = await self._session.scalar(select(func.count()).select_from(scoped.subquery()))
        rows = await self._session.scalars(
            scoped.order_by(Item.created_at.desc(), Item.id.desc()).limit(limit).offset(offset)
        )
        return ItemPage(
            items=[ItemResponse.model_validate(row) for row in rows],
            total=total or 0,
            limit=limit,
            offset=offset,
        )

    async def update(self, item_id: int, data: ItemUpdate) -> Item:
        item = await self._get_or_404(item_id)
        if item.version != data.version:
            raise ConflictError(_STALE_VERSION)

        changes = data.model_dump(exclude_unset=True, exclude={"version"})
        new_name = changes.get("name")
        if new_name is not None and new_name != item.name:
            if await self._name_taken(new_name, excluding_id=item.id):
                raise ConflictError(_DUPLICATE_NAME)

        for field, value in changes.items():
            setattr(item, field, value)
        try:
            await self._session.commit()
        except StaleDataError as exc:  # another request committed between our read and our write
            await self._session.rollback()
            raise ConflictError(_STALE_VERSION) from exc
        except IntegrityError as exc:
            await self._session.rollback()
            raise ConflictError(_DUPLICATE_NAME) from exc
        await self._session.refresh(item)
        return item

    async def delete(self, item_id: int) -> None:
        item = await self._get_or_404(item_id)
        await self._session.delete(item)
        await self._session.commit()
