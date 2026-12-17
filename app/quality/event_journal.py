from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional


def utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class EventJournalStore:
    def __init__(self):
        self.journals: Dict[str, Dict[str, Any]] = {}

    def create_journal(
        self,
        task_id: str,
        tenant_id: str,
        agent_family: str,
        provider: str,
    ) -> str:
        journal_id = str(uuid.uuid4())
        self.journals[journal_id] = {
            "journal_id": journal_id,
            "task_id": task_id,
            "tenant_id": tenant_id,
            "agent_family": agent_family,
            "provider": provider,
            "events": [],
            "completed": False,
            "created_at": utc_iso(),
        }
        return journal_id

    def append_event(
        self,
        journal_id: str,
        event_type: str,
        payload: Dict[str, Any],
    ):
        journal = self.journals.get(journal_id)
        if journal is None:
            return
        journal["events"].append(
            {
                "event_type": event_type,
                "payload": payload,
                "recorded_at": utc_iso(),
            }
        )

    def mark_completed(self, journal_id: str):
        journal = self.journals.get(journal_id)
        if journal is not None:
            journal["completed"] = True
