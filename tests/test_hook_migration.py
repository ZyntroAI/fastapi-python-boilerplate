from __future__ import annotations

import importlib
from pathlib import Path

import pytest

from app.hooks import registry as registry_module
from app.hooks.events import HookEvent
from app.hooks.registry import HookRegistry, register_default_hooks


def _setup_isolated_hooks_dir(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Path:
    """Create a temporary hooks directory with a local base.py and events.py."""
    hooks_dir = tmp_path / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)

    (hooks_dir / "base.py").write_text(
        """
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any

class BaseHook(ABC):
    name: str = "base-hook"
    fail_open: bool = True

    @abstractmethod
    async def execute(self, payload: dict[str, Any]) -> None: ...
""",
        encoding="utf-8",
    )

    (hooks_dir / "events.py").write_text(
        """
from __future__ import annotations
from enum import StrEnum

class HookEvent(StrEnum):
    BACKEND_GENERATE = "backend-generate"
    CHAT_SUMMARY = "chat-summary"
    SECURITY_ALERT = "security-alert"
    TASK_CREATED = "task-created"
""",
        encoding="utf-8",
    )

    # Point registry_module.__file__ to our temporary hooks/registry.py
    fake_registry_file = hooks_dir / "registry.py"
    fake_registry_file.write_text("", encoding="utf-8")
    monkeypatch.setattr(registry_module, "__file__", str(fake_registry_file))

    return hooks_dir


@pytest.mark.asyncio
async def test_register_default_hooks_falls_back_to_kebab_case(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    hooks_dir = _setup_isolated_hooks_dir(tmp_path, monkeypatch)
    seen: list[str] = []
    monkeypatch.setattr("tests.test_hook_migration._SHARED_LOG", seen, raising=False)

    (hooks_dir / "task-hooks.py").write_text(
        """
from __future__ import annotations
from typing import Any
from hooks.base import BaseHook
from tests.test_hook_migration import _SHARED_LOG

class TaskCreatedHook(BaseHook):
    name = "task-created"
    async def execute(self, payload: dict[str, Any]) -> None:
        _SHARED_LOG.append("from-kebab-task-hooks")
""",
        encoding="utf-8",
    )

    monkeypatch.syspath_prepend(str(tmp_path))
    reg = HookRegistry()
    register_default_hooks(reg)

    hooks = reg.list_hooks(HookEvent.TASK_CREATED)
    assert len(hooks) == 1
    await reg.emit(HookEvent.TASK_CREATED, {"id": "1"})
    assert seen == ["from-kebab-task-hooks"]


@pytest.mark.asyncio
async def test_register_default_hooks_prefers_snake_case_over_kebab_case(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    hooks_dir = _setup_isolated_hooks_dir(tmp_path, monkeypatch)
    seen: list[str] = []
    monkeypatch.setattr("tests.test_hook_migration._SHARED_LOG", seen, raising=False)

    # Legacy kebab-case file
    (hooks_dir / "task-hooks.py").write_text(
        """
from __future__ import annotations
from typing import Any
from hooks.base import BaseHook
from tests.test_hook_migration import _SHARED_LOG

class TaskCreatedHook(BaseHook):
    name = "task-created"
    async def execute(self, payload: dict[str, Any]) -> None:
        _SHARED_LOG.append("legacy-kebab")
""",
        encoding="utf-8",
    )

    # Migrated snake_case file
    (hooks_dir / "task_hooks.py").write_text(
        """
from __future__ import annotations
from typing import Any
from hooks.base import BaseHook
from tests.test_hook_migration import _SHARED_LOG

class TaskCreatedHook(BaseHook):
    name = "task-created"
    async def execute(self, payload: dict[str, Any]) -> None:
        _SHARED_LOG.append("migrated-snake")
""",
        encoding="utf-8",
    )

    monkeypatch.syspath_prepend(str(tmp_path))

    # Provide a lightweight `app.hooks` package alias in sys.modules pointing to hooks_dir
    import types
    import sys

    app_pkg = types.ModuleType("app")
    app_pkg.__path__ = [str(tmp_path)]
    hooks_pkg = types.ModuleType("app.hooks")
    hooks_pkg.__path__ = [str(hooks_dir)]
    monkeypatch.setitem(sys.modules, "app", app_pkg)
    monkeypatch.setitem(sys.modules, "app.hooks", hooks_pkg)

    reg = HookRegistry()
    register_default_hooks(reg)

    hooks = reg.list_hooks(HookEvent.TASK_CREATED)
    assert len(hooks) == 1
    await reg.emit(HookEvent.TASK_CREATED, {"id": "2"})
    assert seen == ["migrated-snake"]


def test_snake_module_internal_import_error_is_not_swallowed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    hooks_dir = _setup_isolated_hooks_dir(tmp_path, monkeypatch)

    (hooks_dir / "backend_hooks.py").write_text(
        """
import missing_internal_dependency_xyz  # noqa: F401
""",
        encoding="utf-8",
    )

    import types
    import sys

    app_pkg = types.ModuleType("app")
    app_pkg.__path__ = [str(tmp_path)]
    hooks_pkg = types.ModuleType("app.hooks")
    hooks_pkg.__path__ = [str(hooks_dir)]
    monkeypatch.setitem(sys.modules, "app", app_pkg)
    monkeypatch.setitem(sys.modules, "app.hooks", hooks_pkg)

    reg = HookRegistry()
    with pytest.raises(ModuleNotFoundError, match="missing_internal_dependency_xyz"):
        register_default_hooks(reg)
