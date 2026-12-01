# app/constants/api_paths.py
class ApiPath:
    USERS = "/users"
    USER_BY_ID = "/users/{user_id}"
    ORDERS = "/orders"
    ORDER_BY_ID = "/orders/{order_id}"

# usage
from app.constants.api_paths import ApiPath

@router.get(ApiPath.USER_BY_ID)
async def get_user(user_id: int):
    ...
