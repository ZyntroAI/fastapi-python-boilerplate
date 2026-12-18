from __future__ import annotations

from typing import Final


class ApiPath:
    """Path constants following prefix + relative subpath convention."""

    HEALTH: Final = "/health"
    HEALTH_READY: Final = "/health/ready"

    AUTH: Final = "/auth"
    AUTH_LOGIN: Final = "/login"
    AUTH_SESSION: Final = "/session"

    USERS: Final = "/users"
    USERS_ME: Final = "/me"
    USER_BY_ID: Final = "/{user_id}"

    ITEMS: Final = "/items"
    ORDERS: Final = "/orders"
    ORDER_BY_ID: Final = "/{order_id}"
