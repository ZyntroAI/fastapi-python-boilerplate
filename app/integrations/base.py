from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseIntegration(ABC):
    """Base lifecycle contract for external service clients."""

    name: str = "base-integration"

    async def startup(self) -> None:
        """Initialize underlying clients or connection pools."""

    @abstractmethod
    async def health_check(self) -> dict[str, Any]:
        """Return basic readiness/health metadata for the integration."""

    async def aclose(self) -> None:
        """Release external connections and resources cleanly."""
