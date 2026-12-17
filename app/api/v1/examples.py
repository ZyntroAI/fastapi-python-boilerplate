import json
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.example import ExampleCreate, ExampleRead
from app.crud.example import create_example, get_example, list_examples
from app.core.dependencies import get_current_user, get_current_admin_user
from app.core.cache import redis_client
from app.core.rate_limit import rate_limit
from app.models.user import User

router = APIRouter(prefix="/examples", tags=["examples"])


@router.post("/", response_model=ExampleRead)
async def create(
    request: Request,
    example: ExampleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    await rate_limit(request, limit=10, window_seconds=60)
    result = create_example(db, example)
    redis_client.delete("examples:list")
    return result


@router.get("/", response_model=list[ExampleRead])
async def list_all(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    await rate_limit(request, limit=20, window_seconds=60)
    cached = redis_client.get("examples:list")
    if cached:
        return json.loads(cached)
    data = list_examples(db)
    serialized = [{"id": item.id, "name": item.name} for item in data]
    redis_client.setex("examples:list", 60, json.dumps(serialized))
    return data


@router.get("/{example_id}", response_model=ExampleRead)
async def read(
    request: Request,
    example_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    await rate_limit(request, limit=20, window_seconds=60)
    db_example = get_example(db, example_id)
    if not db_example:
        raise HTTPException(status_code=404, detail="Example not found")
    return db_example


@router.delete("/{example_id}")
async def delete_example(
    request: Request,
    example_id: int,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_current_admin_user)
):
    await rate_limit(request, limit=5, window_seconds=60)
    db_example = get_example(db, example_id)
    if not db_example:
        raise HTTPException(status_code=404, detail="Example not found")
    db.delete(db_example)
    db.commit()
    redis_client.delete("examples:list")
    return {"ok": True}
