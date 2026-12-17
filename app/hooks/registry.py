from __future__ import annotations

import importlib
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


def _extract_hook_class(module: object, class_name: str) -> type[BaseHook] | None:
    cls = getattr(module, class_name, None)
    if isinstance(cls, type) and issubclass(cls, BaseHook):
        return cls
    return None


def _load_from_snake_module(module_name: str, class_name: str) -> type[BaseHook] | None:
    """Load hook class using standard Python module import (e.g. app.hooks.backend_hooks)."""
    try:
        module = importlib.import_module(f"app.hooks.{module_name}")
    except ModuleNotFoundError as exc:
        if exc.name in {f"app.hooks.{module_name}", module_name}:
            return None
        raise
    return _extract_hook_class(module, class_name)


def _load_from_kebab_file(file_path: Path, class_name: str) -> type[BaseHook] | None:
    """Fallback loader for legacy hyphenated filenames (e.g. backend-hooks.py)."""
    if not file_path.exists():
        return None
    module_name = f"_app_hooks_legacy_{file_path.stem.replace('-', '_')}"
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return _extract_hook_class(module, class_name)


def _resolve_hook_class(
    hooks_dir: Path,
    snake_stem: str,
    kebab_filename: str,
    class_name: str,
) -> tuple[type[BaseHook] | None, str | None]:
    """Prefer new snake_case module, falling back to legacy kebab-case file."""
    snake_cls = _load_from_snake_module(snake_stem, class_name)
    if snake_cls is not None:
        return snake_cls, f"{snake_stem}.py"

    kebab_path = hooks_dir / kebab_filename
    kebab_cls = _load_from_kebab_file(kebab_path, class_name)
    if kebab_cls is not None:
        logger.debug(
            "Loaded hook from legacy kebab-case file; consider migrating to snake_case",
            extra={"class_name": class_name, "legacy_file": kebab_filename},
        )
        return kebab_cls, kebab_filename

    return None, None


def register_default_hooks(target_registry: HookRegistry | None = None) -> HookRegistry:
    """Register built-in hooks, supporting both snake_case (new) and kebab-case (legacy) files."""
    reg = target_registry or registry
    hooks_dir = Path(__file__).resolve().parent

    # (event, new_snake_stem, legacy_kebab_filename, class_name, priority)
    hook_specs: list[tuple[HookEvent, str, str, str, int]] = [
        (HookEvent.BACKEND_GENERATE, "backend_hooks", "backend-hooks.py", "BackendGenerateHook", 100),
        (HookEvent.CHAT_SUMMARY, "chat_hooks", "chat-hooks.py", "ChatSummaryHook", 100),
        (HookEvent.SECURITY_ALERT, "security_hooks", "security-hooks.py", "SecurityAlertHook", 10),
        (HookEvent.TASK_CREATED, "task_hooks", "task-hooks.py", "TaskCreatedHook", 100),
    ]

    for event, snake_stem, kebab_filename, class_name, priority in hook_specs:
        hook_cls, source_name = _resolve_hook_class(
            hooks_dir=hooks_dir,
            snake_stem=snake_stem,
            kebab_filename=kebab_filename,
            class_name=class_name,
        )
        if hook_cls is not None:
            reg.register(event, hook_cls(), priority=priority)
            logger.debug(
                "Registered default hook",
                extra={"event": str(event), "hook_class": class_name, "source": source_name},
            )

    return reg


registry = HookRegistry()
