from __future__ import annotations
import random
from typing import Callable, Any


class FailureInjection:
    """
    Controlled chaos for reliability testing only.
    MUST be completely disabled in production.
    """

    def __init__(self, enabled: bool, crash_probability: float = 0.05):
        self.enabled = enabled
        self.crash_probability = crash_probability

    def maybe_crash(self):
        if not self.enabled:
            return
        if random.random() < self.crash_probability:
            raise RuntimeError("INJECTED_PROCESS_CRASH")

    def wrap(self, fn: Callable, *args, **kwargs) -> Any:
        self.maybe_crash()
        return fn(*args, **kwargs)
