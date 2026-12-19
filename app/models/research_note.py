from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4
from pydantic import ConfigDict, Field
from sqlmodel import SQLModel


class ResearchNoteBase(SQLModel):
    title: str = Field(min_length=1, max_length=200)
    summary: Optional[str] = Field(default=None, max_length=2000)
    source_url: Optional[str] = Field(default=None, max_length=2048)
    is_archived: bool = Field(default=False)


class ResearchNote(ResearchNoteBase, table=True):
    __tablename__ = "research_notes"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    owner_id: str = Field(index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ResearchNoteCreate(ResearchNoteBase):
    model_config = ConfigDict(extra="forbid")


class ResearchNoteUpdate(SQLModel):
    model_config = ConfigDict(extra="forbid")

    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    summary: Optional[str] = Field(default=None, max_length=2000)
    source_url: Optional[str] = Field(default=None, max_length=2048)
    is_archived: Optional[bool] = Field(default=None)


class ResearchNotePublic(ResearchNoteBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    owner_id: str
    created_at: datetime
    updated_at: datetime
