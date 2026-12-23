from __future__ import annotations
import uuid
from app.repository import InboxRepository


class WebhookInbox:
    def __init__(self):
        self.repo = InboxRepository()

    def receive(self, event_type: str, raw_payload: dict) -> str:
        inbox_id = str(uuid.uuid4())
        self.repo.insert(inbox_id, event_type, raw_payload)
        return inbox_id

    def process_unprocessed(self):
        records = self.repo.find_unprocessed()
        for rec in records:
            self.handle_event(rec)
            self.repo.mark_processed(rec.id)

    def handle_event(self, record):
        pass
