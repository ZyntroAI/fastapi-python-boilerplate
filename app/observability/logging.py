from __future__ import annotations
import logging
import sys
from pythonjsonlogger import jsonlogger


def setup_structured_logging():
    root = logging.getLogger()
    root.setLevel(logging.INFO)

    handler = logging.StreamHandler(sys.stdout)
    formatter = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s %(tenant_id)s %(task_id)s %(message_id)s"
    )
    handler.setFormatter(formatter)
    root.addHandler(handler)
