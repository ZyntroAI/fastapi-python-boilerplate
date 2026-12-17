from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.example import ExampleCreate, ExampleRead
from app.crud.example import create_example, get_example, list_examples
from app.core.dependencies import get_current_user, get_current_admin_user
from app.models.user import User

router = APIRouter(prefix="/examples", tags=["examples"])


@router.post("/", response_model=ExampleRead)
def create(
    example: ExampleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_example(db, example)


@router.get("/", response_model=list[ExampleRead])
def list_all(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return list_examples(db)


@router.get("/{example_id}", response_model=ExampleRead)
def read(
    example_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_example = get_example(db, example_id)
    if not db_example:
        raise HTTPException(status_code=404, detail="Example not found")
    return db_example


# 🚨 Admin‑only endpoint
@router.delete("/{example_id}")
def delete_example(
    example_id: int,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_current_admin_user)
):
    db_example = get_example(db, example_id)
    if not db_example:
        raise HTTPException(status_code=404, detail="Example not found")
    db.delete(db_example)
    db.commit()
    return {"ok": True}
