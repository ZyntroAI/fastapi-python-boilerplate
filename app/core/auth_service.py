import httpx
from typing import Optional
from pydantic import BaseModel
from app.core.config import settings

class UserInfo(BaseModel):
id: str
email: str
name: Optional[str] = None
avatar: Optional[str] = None

class GoogleOAuth:
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"

@classmethod
def get_auth_url(cls) -> str:
return (
f"{cls.AUTH_URL}?response_type=code"
f"&client_id={settings.GOOGLE_CLIENT_ID}"
f"&redirect_uri={settings.GOOGLE_REDIRECT_URI}"
f"&scope=openid%20email%20profile"
)

@classmethod
async def get_user_info(cls, code: str) -> UserInfo:
async with httpx.AsyncClient() as client:
# Exchange code for token
token_resp = await client.post(cls.TOKEN_URL, data={
"code": code,
"client_id": settings.GOOGLE_CLIENT_ID,
"client_secret": settings.GOOGLE_CLIENT_SECRET,
"redirect_uri": settings.GOOGLE_REDIRECT_URI,
"grant_type": "authorization_code"
})
token_data = token_resp.json()
access_token = token_data.get("access_token")

# Get user info
user_resp = await client.get(
cls.USERINFO_URL,
headers={"Authorization": f"Bearer {access_token}"}
)
user_data = user_resp.json()
return UserInfo(
id=user_data["sub"],
email=user_data["email"],
name=user_data.get("name"),
avatar=user_data.get("picture")
)

class GitHubOAuth:
AUTH_URL = "https://github.com/login/oauth/authorize"
TOKEN_URL = "https://github.com/login/oauth/access_token"
USERINFO_URL = "https://api.github.com/user"

@classmethod
def get_auth_url(cls) -> str:
return (
f"{cls.AUTH_URL}?client_id={settings.GITHUB_CLIENT_ID}"
f"&redirect_uri={settings.GITHUB_REDIRECT_URI}"
f"&scope=user:email"
)

@classmethod
async def get_user_info(cls, code: str) -> UserInfo:
async with httpx.AsyncClient(headers={"Accept": "application/json"}) as client:
# Exchange code for token
token_resp = await client.post(cls.TOKEN_URL, data={
"code": code,
"client_id": settings.GITHUB_CLIENT_ID,
"client_secret": settings.GITHUB_CLIENT_SECRET,
"redirect_uri": settings.GITHUB_REDIRECT_URI
})
token_data = token_resp.json()
access_token = token_data.get("access_token")

# Get user info
user_resp = await client.get(
cls.USERINFO_URL,
headers={"Authorization": f"Bearer {access_token}"}
)
user_data = user_resp.json()

# Get email (may be private)
email = user_data.get("email")
if not email:
emails_resp = await client.get(
"https://api.github.com/user/emails",
headers={"Authorization": f"Bearer {access_token}"}
)
emails = emails_resp.json()
primary = next((e for e in emails if e["primary"]), None)
if primary:
email = primary["email"]

return UserInfo(
id=str(user_data["id"]),
email=email,
name=user_data.get("login"),
avatar=user_data.get("avatar_url")
)
