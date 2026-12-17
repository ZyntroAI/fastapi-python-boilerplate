from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.db.session import build_engine, build_sessionmaker
from app.hooks.registry import register_default_hooks, registry


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    engine = build_engine(settings)
    session_factory = build_sessionmaker(engine)
    hook_registry = register_default_hooks(registry)

    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.hook_registry = hook_registry

    try:
        yield
    finally:
        await engine.dispose()
