from __future__ import annotations
from app.repository import OutboxRepository


class OutboxProcessor:
    def __init__(self):
        self.repo = OutboxRepository()

    def dispatch_pending(self):
        messages = self.repo.find_undispatched()
        for msg in messages:
            self.send(msg)
            self.repo.mark_dispatched(msg.id)

    def send(self, message):
        pass
