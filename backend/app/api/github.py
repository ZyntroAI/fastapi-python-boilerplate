
from fastapi import APIRouter, HTTPException
from app.services.github_app import GitHubAppClient
from app.core.config import settings

router = APIRouter(
    prefix="/github",
    tags=["GitHub Integration"],
)

github = GitHubAppClient(
    app_id=settings.GITHUB_APP_ID,
    private_key=settings.GITHUB_PRIVATE_KEY,
)


@router.get("/installations/{owner}/{repo}")
async def get_installation(owner: str, repo: str):
    try:
        return await github.get_installation(
            owner,
            repo,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="GitHub installation lookup failed",
        ) from exc


@router.post("/installations/{installation_id}/token")
async def create_token(installation_id: int):
    try:
        return await github.create_installation_token(
            installation_id=installation_id,
            permissions={
                "contents": "read",
                "pull_requests": "write",
                "metadata": "read",
            },
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="GitHub token creation failed",
        ) from exc
