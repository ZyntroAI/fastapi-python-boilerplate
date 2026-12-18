# app/constants/api_paths.py
from typing import Final


class ApiPath:
    HEALTH: Final = "/health"
    AUTH: Final = "/auth"
    USERS: Final = "/users"
    USERS_ME: Final = "/me"
    USER_BY_ID: Final = "/{user_id}"
    ITEMS: Final = "/items"
    ORDERS: Final = "/orders"
    ORDER_BY_ID: Final = "/{order_id}"
