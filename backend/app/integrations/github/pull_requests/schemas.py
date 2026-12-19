from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, ConfigDict


class ReadinessStatus(str, Enum):
    PASS = "PASS"
    PENDING = "PENDING"
    FAIL = "FAIL"
    BLOCKED = "BLOCKED"


class CheckStatus(str, Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    PENDING = "pending"
    NEUTRAL = "neutral"
    SKIPPED = "skipped"
    UNKNOWN = "unknown"


class ReviewState(str, Enum):
    APPROVED = "APPROVED"
    CHANGES_REQUESTED = "CHANGES_REQUESTED"
    COMMENTED = "COMMENTED"
    DISMISSED = "DISMISSED"
    PENDING = "PENDING"


class CheckItem(BaseModel):
    name: str
    status: str
    conclusion: str | None = None
    details_url: str | None = None


class ReviewItem(BaseModel):
    reviewer: str
    state: str
    submitted_at: datetime | None = None


class ConversationItem(BaseModel):
    id: int
    author: str
    body: str = ""
    created_at: datetime | None = None
    kind: str
    is_reply: bool = False


class TimelineItem(BaseModel):
    event: str
    actor: str | None = None
    created_at: datetime | None = None


class ReadinessResult(BaseModel):
    status: ReadinessStatus
    blockers: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    required_approvals: int
    actual_approvals: int
    required_checks: list[str]
    failed_checks: list[str] = Field(default_factory=list)
    pending_checks: list[str] = Field(default_factory=list)
    unresolved_conversations: int | None = None


class PullRequestOverview(BaseModel):
    model_config = ConfigDict(extra="ignore")

    repository: str
    number: int
    title: str
    state: str
    author: str
    url: str
    base_branch: str
    head_branch: str
    head_sha: str

    draft: bool = False
    mergeable: bool | None = None

    checks: list[CheckItem] = Field(default_factory=list)
    reviews: list[ReviewItem] = Field(default_factory=list)
    conversations: list[ConversationItem] = Field(default_factory=list)
    timeline: list[TimelineItem] = Field(default_factory=list)

    readiness: ReadinessResult
    generated_at: datetime
    metadata: dict[str, Any] = Field(default_factory=dict)
