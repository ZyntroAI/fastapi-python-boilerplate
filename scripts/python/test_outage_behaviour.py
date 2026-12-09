"""What a replica does when Redis is lost: readiness stays up, chat degrades, streams end."""

import asyncio

from app.chat_events import chat_events
from app.streaming import KEEP_ALIVE
from fastapi.testclient import TestClient
from redis.exceptions import ConnectionError as RedisConnectionError
from services.realtime import ConnectionManager


def _fanout_down(client: TestClient) -> None:
    client.app.state.fanout_ready = lambda: False


def test_an_open_stream_ends_when_this_replica_loses_fanout() -> None:
    async def scenario() -> None:
        ready = {"value": True}
        frames = chat_events(
            ConnectionManager(),
            "lobby",
            heartbeat_seconds=0.02,
            is_fanout_ready=lambda: ready["value"],
        )
        assert await anext(frames) == KEEP_ALIVE
        ready["value"] = False
        assert [frame async for frame in frames] == []

    asyncio.run(scenario())


def test_readiness_stays_200_when_only_fanout_is_down(client: TestClient) -> None:
    _fanout_down(client)
    response = client.get("/health/ready")
    assert response.status_code == 200
    assert "fanout" not in response.json()["checks"]


def test_the_chat_health_endpoint_reports_fanout_down(client: TestClient) -> None:
    assert client.get("/health/chat").status_code == 200
    _fanout_down(client)
    response = client.get("/health/chat")
    assert response.status_code == 503
    assert response.json()["status"] == "unavailable"


def test_items_keep_working_while_chat_fanout_is_down(client: TestClient) -> None:
    _fanout_down(client)
    assert client.get("/items").status_code == 200


def test_posting_is_503_while_fanout_is_down_and_stores_nothing(client: TestClient) -> None:
    _fanout_down(client)
    response = client.post("/chat/rooms/lobby/messages", json={"author": "ana", "text": "hi"})
    assert response.status_code == 503
    assert response.headers["Retry-After"] == "5"
    assert response.json()["error"]["code"] == "chat_unavailable"
    assert client.get("/chat/rooms/lobby/messages").json() == []


def test_opening_a_stream_is_503_while_fanout_is_down(client: TestClient) -> None:
    ticket = client.post("/chat/rooms/lobby/tickets").json()["ticket"]
    _fanout_down(client)
    response = client.get("/chat/rooms/lobby/events", params={"ticket": ticket})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "chat_unavailable"


def test_posting_during_a_storage_outage_is_503_and_leaks_nothing(
    client: TestClient, monkeypatch
) -> None:
    async def broken_append(message: object) -> None:
        raise RedisConnectionError("connect to 10.0.0.7:6379 refused")

    monkeypatch.setattr(client.app.state.chat_store, "append", broken_append)
    response = client.post("/chat/rooms/lobby/messages", json={"author": "ana", "text": "hi"})
    assert response.status_code == 503
    assert response.headers["Retry-After"] == "5"
    assert response.json()["error"]["code"] == "chat_unavailable"
    assert "10.0.0.7" not in response.text
