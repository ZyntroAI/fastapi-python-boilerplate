from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.db.session import build_engine, build_sessionmaker


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    engine = build_engine(settings)
    session_factory = build_sessionmaker(engine)

    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory

    try:
        yield
    finally:
        await engine.dispose()
