"""CORS configuration driven by environment variables.

Env:
    CORS_ORIGINS  comma-separated list, e.g.
                  "https://app.example.com,https://admin.example.com"
                  defaults to common local dev origins.
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

DEFAULT_ORIGINS = "http://localhost:3000,http://localhost:8000,http://127.0.0.1:3000"


def setup_cors(app: FastAPI) -> None:
    origins = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", DEFAULT_ORIGINS).split(",")
        if origin.strip()
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
        max_age=600,
    )
