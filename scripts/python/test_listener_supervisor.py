"""The fan-out listener supervises itself: it restarts, backs off, and still stops on cancel."""

import asyncio
import logging

import pytest
from fakeredis import FakeAsyncRedis, FakeServer
from services import redis_relay
from services.realtime import ConnectionManager
from services.redis_relay import RedisRelay, channel_for
from services.sessions import ChatMessage, encode_message


class _FlakyRelay(RedisRelay):
    """Fails the first `failures` times, before it subscribes, to simulate a listener bug."""

    def __init__(self, client: FakeAsyncRedis, failures: int) -> None:
        super().__init__(client)
        self.failures_left = failures

    async def _listen(self, connections: ConnectionManager) -> None:
        if self.failures_left:
            self.failures_left -= 1
            raise RuntimeError("simulated listener bug")
        await super()._listen(connections)


def _msg(text: str) -> ChatMessage:
    return ChatMessage(
        id=text, room_id="lobby", author="ana", text=text, created_at="2026-01-01T00:00:00+00:00"
    )


def test_listener_restarts_after_an_unexpected_error(caplog: pytest.LogCaptureFixture) -> None:
    async def scenario() -> None:
        client = FakeAsyncRedis(server=FakeServer(), decode_responses=True)
        relay = _FlakyRelay(client, failures=1)
        connections = ConnectionManager()
        listener = asyncio.create_task(relay.run(connections))
        try:
            # Ready only after the restart, so this also proves the listener came back.
            await asyncio.wait_for(relay.ready.wait(), 5)
            async with connections.subscribe("lobby") as subscriber:
                await client.publish(channel_for("lobby"), encode_message(_msg("after-restart")))
                received = await asyncio.wait_for(subscriber.queue.get(), 5)
                assert received.text == "after-restart"
            assert not listener.done()
        finally:
            listener.cancel()
            await asyncio.gather(listener, return_exceptions=True)
            await client.aclose()

    with caplog.at_level(logging.ERROR):
        asyncio.run(scenario())
    assert "chat fan-out listener failed" in caplog.text
    assert "simulated listener bug" in caplog.text


def test_cancellation_still_stops_the_listener() -> None:
    async def scenario() -> None:
        client = FakeAsyncRedis(server=FakeServer(), decode_responses=True)
        relay = RedisRelay(client)
        listener = asyncio.create_task(relay.run(ConnectionManager()))
        try:
            await asyncio.wait_for(relay.ready.wait(), 5)
            listener.cancel()
            results = await asyncio.gather(listener, return_exceptions=True)
            assert isinstance(results[0], asyncio.CancelledError)
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_backoff_grows_while_the_listener_keeps_failing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(redis_relay, "INITIAL_BACKOFF_SECONDS", 0.01)
    monkeypatch.setattr(redis_relay, "MAX_BACKOFF_SECONDS", 1.0)

    async def scenario() -> None:
        client = FakeAsyncRedis(server=FakeServer(), decode_responses=True)
        relay = _FlakyRelay(client, failures=3)  # sleeps 0.01, 0.02, 0.04, then runs
        listener = asyncio.create_task(relay.run(ConnectionManager()))
        try:
            await asyncio.wait_for(relay.ready.wait(), 5)
            assert relay._backoff == pytest.approx(0.08)
        finally:
            listener.cancel()
            await asyncio.gather(listener, return_exceptions=True)
            await client.aclose()

    asyncio.run(scenario())


def test_backoff_starts_over_after_a_stable_session(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(redis_relay, "INITIAL_BACKOFF_SECONDS", 0.01)
    monkeypatch.setattr(redis_relay, "STABLE_SECONDS", 0.0)  # every session counts as stable

    async def scenario() -> None:
        client = FakeAsyncRedis(server=FakeServer(), decode_responses=True)
        relay = _FlakyRelay(client, failures=3)
        listener = asyncio.create_task(relay.run(ConnectionManager()))
        try:
            await asyncio.wait_for(relay.ready.wait(), 5)
            assert relay._backoff == pytest.approx(
                0.02
            )  # reset before each sleep, so it never grows
        finally:
            listener.cancel()
            await asyncio.gather(listener, return_exceptions=True)
            await client.aclose()

    asyncio.run(scenario())
