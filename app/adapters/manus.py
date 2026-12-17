# app/adapters/manus.py
import httpx
import hmac
import hashlib
from app.adapters.base import ToolAdapter, ToolExecution

class ManusAdapter(ToolAdapter):
    def __init__(self, webhook_url: str, secret: str):
        self.webhook_url = webhook_url
        self.secret = secret
        self.client = httpx.AsyncClient(timeout=15.0)

    def _sign(self, payload: str) -> str:
        return hmac.new(
            self.secret.encode(),
            payload.encode(),
            hashlib.sha256,
        ).hexdigest()

    async def execute(
        self,
        arguments: dict,
        idempotency_key: str,
    ) -> ToolExecution:
        payload = arguments
        signature = self._sign(str(payload))

        resp = await self.client.post(
            self.webhook_url,
            json=payload,
            headers={
                "X-Idempotency-Key": idempotency_key,
                "X-Signature": f"sha256={signature}",
            },
        )
        resp.raise_for_status()
        return ToolExecution(data={"delivered": True, "response": resp.json()})

    async def reconcile(self, idempotency_key: str, input_hash: str) -> str:
        # Query Manus status API to verify delivery
        return "unknown"  # Implement based on Manus status endpoint
