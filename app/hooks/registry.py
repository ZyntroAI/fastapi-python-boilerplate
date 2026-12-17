from __future__ import annotations

import importlib.util
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .base import BaseHook
from .events import HookEvent

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class _RegisteredHook:
    hook: BaseHook
    priority: int = 100


class HookRegistry:
    """Registry and async dispatcher for event hooks."""

    def __init__(self) -> None:
        self._hooks: dict[str, list[_RegisteredHook]] = {}

    def register(
        self,
        event: HookEvent | str,
        hook: BaseHook,
        *,
        priority: int = 100,
    ) -> None:
        event_key = str(event)
        entries = self._hooks.setdefault(event_key, [])
        entries.append(_RegisteredHook(hook=hook, priority=priority))
        entries.sort(key=lambda item: item.priority)

    def clear(self, event: HookEvent | str | None = None) -> None:
        if event is None:
            self._hooks.clear()
            return
        self._hooks.pop(str(event), None)

    def list_hooks(self, event: HookEvent | str) -> list[BaseHook]:
        return [entry.hook for entry in self._hooks.get(str(event), [])]

    async def emit(
        self,
        event: HookEvent | str,
        payload: dict[str, Any] | None = None,
    ) -> None:
        event_key = str(event)
        data = payload or {}
        entries = list(self._hooks.get(event_key, []))

        for entry in entries:
            hook = entry.hook
            try:
                await hook.execute(data)
            except Exception as exc:
                if hook.fail_open:
                    logger.warning(
                        "Hook failed in fail-open mode; continuing dispatch",
                        extra={
                            "event": event_key,
                            "hook_name": hook.name,
                            "error": str(exc),
                        },
                        exc_info=True,
                    )
                    continue

                logger.error(
                    "Hook failed in fail-closed mode; aborting dispatch",
                    extra={
                        "event": event_key,
                        "hook_name": hook.name,
                        "error": str(exc),
                    },
                    exc_info=True,
                )
                raise


def _load_class_from_kebab_file(file_path: Path, class_name: str) -> type[BaseHook] | None:
    """Safely load a hook class from a hyphenated filename if present."""
    if not file_path.exists():
        return None
    module_name = f"_app_hooks_dynamic_{file_path.stem.replace('-', '_')}"
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cls = getattr(module, class_name, None)
    if isinstance(cls, type) and issubclass(cls, BaseHook):
        return cls
    return None


def register_default_hooks(target_registry: HookRegistry | None = None) -> HookRegistry:
    """Register built-in hooks without executing side effects on package import."""
    reg = target_registry or registry
    hooks_dir = Path(__file__).resolve().parent

    hook_specs: list[tuple[HookEvent, str, str, int]] = [
        (HookEvent.BACKEND_GENERATE, "backend-hooks.py", "BackendGenerateHook", 100),
        (HookEvent.CHAT_SUMMARY, "chat-hooks.py", "ChatSummaryHook", 100),
        (HookEvent.SECURITY_ALERT, "security-hooks.py", "SecurityAlertHook", 10),
        (HookEvent.TASK_CREATED, "task-hooks.py", "TaskCreatedHook", 100),
    ]

    for event, filename, class_name, priority in hook_specs:
        hook_cls = _load_class_from_kebab_file(hooks_dir / filename, class_name)
        if hook_cls is not None:
            reg.register(event, hook_cls(), priority=priority)

    return reg


registry = HookRegistry()
