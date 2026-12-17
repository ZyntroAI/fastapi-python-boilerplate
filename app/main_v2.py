
# app/main_v2.py

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import get_settings
from app.api.v1.api import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.ready = False

    try:
        # Initialize resources here
        app.state.ready = True
        yield
    finally:
        app.state.ready = False
        # Close resources here


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        debug=settings.DEBUG,
        lifespan=lifespan,
    )

    app.include_router(
        api_router,
        prefix=settings.API_V1_STR,
    )

    return app


app = create_app()
