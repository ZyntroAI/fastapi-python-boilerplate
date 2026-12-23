from __future__ import annotations
from app.inbox import WebhookInbox


class ManusAdapter:
    def submit(self, task):
        pass

    def reconcile(self):
        """Periodically poll Manus to catch any callbacks that were lost."""
        pass
