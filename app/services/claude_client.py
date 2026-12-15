# app/services/claude_client.py
import httpx

ANTHROPIC_VERSION = "2023-06-01"


class ClaudeClient:
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.anthropic.com",
        read_timeout: float = 120.0,  # long generations need a generous read timeout
    ):
        self._client = httpx.AsyncClient(
            base_url=base_url,
            headers={
                "x-api-key": api_key,
                "anthropic-version": ANTHROPIC_VERSION,
                "content-type": "application/json",
            },
            timeout=httpx.Timeout(connect=5.0, read=read_timeout, write=10.0, pool=5.0),
            limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
        )

    async def send_message(self, payload: dict) -> dict:
        resp = await self._client.post("/v1/messages", json=payload)
        resp.raise_for_status()
        return resp.json()

    async def aclose(self) -> None:
        await self._client.aclose()
