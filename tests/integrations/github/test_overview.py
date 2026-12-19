import pytest

from unittest.mock import AsyncMock

from backend.app.integrations.github.pull_requests import (
    overview,
)

from backend.app.integrations.github.pull_requests.schemas import (
    CheckItem,
    ReviewItem,
)


@pytest.mark.asyncio
async def test_pull_request_overview(monkeypatch):

    client = AsyncMock()

    client.get = AsyncMock(
        return_value={
            "number": 125,
            "title": "Add PR Overview API",
            "state": "open",
            "draft": False,
            "mergeable": True,
            "html_url": "https://github.com/ZyntroAI/new-crystalcastle/pull/125",
            "user": {"login": "developer"},
            "head": {
                "sha": "abc123",
                "ref": "feature/pr-overview",
                "repo": {
                    "full_name": "ZyntroAI/new-crystalcastle"
                },
            },
            "base": {
                "ref": "main"
            },
        }
    )

    async def mock_checks(*args, **kwargs):
        return [
            CheckItem(
                name="ci",
                status="completed",
                conclusion="success",
            )
        ]

    async def mock_reviews(*args, **kwargs):
        return [
            ReviewItem(
                reviewer="reviewer1",
                state="APPROVED",
            )
        ]

    async def mock_conversations(*args, **kwargs):
        return []

    async def mock_timeline(*args, **kwargs):
        return []

    monkeypatch.setattr(
        overview,
        "get_pull_request_checks",
        mock_checks,
    )

    monkeypatch.setattr(
        overview,
        "get_pull_request_reviews",
        mock_reviews,
    )

    monkeypatch.setattr(
        overview,
        "get_pull_request_conversations",
        mock_conversations,
    )

    monkeypatch.setattr(
        overview,
        "get_pull_request_timeline",
        mock_timeline,
    )

    monkeypatch.setenv(
        "GITHUB_REQUIRED_CHECKS",
        "ci",
    )

    monkeypatch.setenv(
        "GITHUB_REQUIRED_APPROVALS",
        "1",
    )

    result = await overview.get_pull_request_overview(
        client,
        "ZyntroAI",
        "new-crystalcastle",
        125,
    )

    assert result.number == 125
    assert result.author == "developer"
    assert result.readiness.status.value == "PASS"
    assert len(result.checks) == 1
    assert len(result.reviews) == 1
