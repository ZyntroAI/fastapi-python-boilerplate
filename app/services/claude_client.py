# app/services/claude_client.py
import httpx

class ClaudeClient:
    def __init__(...):
        ...
        self._client: httpx.AsyncClient | None = None # ✅ เก็บ instance ไว้ใช้ซ้ำ

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=self.timeout)
        return self._client

    async def send_message(self, ...):
        client = await self._get_client()
        resp = await client.post(...) # ✅ ใช้ client เดิม