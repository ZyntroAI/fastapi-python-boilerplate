from sqlalchemy.orm import Session

from app.models.example import Example
from app.schemas.example import ExampleCreate


def create_example(db: Session, example: ExampleCreate) -> Example:
    db_example = Example(name=example.name)
    db.add(db_example)
    db.commit()
    db.refresh(db_example)
    return db_example


def get_example(db: Session, example_id: int) -> Example | None:
    return db.query(Example).filter(Example.id == example_id).first()


def list_examples(db: Session) -> list[Example]:
    return db.query(Example).all()
