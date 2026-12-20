# app/api/callback.py
from __future__ import annotations

from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.config import Settings, get_settings
from app.core.security import create_access_token

router = APIRouter()

SettingsDep = Annotated[Settings, Depends(get_settings)]


@router.get("/callback")
async def auth_callback(
    request: Request,
    code: str,
    settings: SettingsDep,
    state: str | None = None,
) -> RedirectResponse:
    """Handle OAuth2 callback, exchange the code, and issue an app JWT."""
    if not settings.oauth_configured:
        raise HTTPException(status_code=503, detail="OAuth is not configured")

    stored_state = request.cookies.get("oauth_state")
    if stored_state and state != stored_state:
        raise HTTPException(status_code=400, detail="Invalid state parameter")

    verifier = request.cookies.get("code_verifier")
    if not verifier:
        raise HTTPException(status_code=400, detail="Missing code verifier")

    token_data = {
        "client_id": settings.OAUTH_CLIENT_ID,
        "client_secret": (
            settings.OAUTH_CLIENT_SECRET.get_secret_value()
            if settings.OAUTH_CLIENT_SECRET is not None
            else None
        ),
        "code": code,
        "redirect_uri": settings.OAUTH_CALLBACK_URL,
        "grant_type": "authorization_code",
        "code_verifier": verifier,
    }

    async with httpx.AsyncClient() as client:
        token_resp = await client.post(settings.OAUTH_TOKEN_URL, data=token_data)
        if token_resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Token exchange failed")

        access_token = token_resp.json().get("access_token")
        if not isinstance(access_token, str) or not access_token:
            raise HTTPException(status_code=400, detail="Token exchange failed")

        user_resp = await client.get(
            settings.OAUTH_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if user_resp.status_code != 200:
            raise HTTPException(status_code=502, detail="Failed to fetch user info")
        user_info = user_resp.json()

    email = user_info.get("email")
    if not isinstance(email, str) or not email:
        raise HTTPException(status_code=400, detail="OAuth provider returned no email")

    app_token = create_access_token(
        {
            "sub": email,
            "name": user_info.get("name"),
            "picture": user_info.get("picture"),
        }
    )

    response = RedirectResponse(
        url=f"{settings.FRONTEND_URL}/auth/success?token={app_token}",
    )
    response.delete_cookie("oauth_state")
    response.delete_cookie("code_verifier")
    return response
