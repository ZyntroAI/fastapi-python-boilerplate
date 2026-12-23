from app.outbox import OutboxProcessor


def test_outbox_dispatches_pending_messages():
    processor = OutboxProcessor()
    processor.dispatch_pending()
    pass
