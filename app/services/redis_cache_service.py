@staticmethod
def _build_cache_key(
    tenant_id: UUID,
    namespace: str,
    unique_identifier: str,
    user_id: UUID | None = None,
) -> str:
    if ":" in namespace or "*" in namespace:
        raise ValueError("namespace must not contain ':' or '*'")
    parts = [f"tenant:{tenant_id}", namespace]
    if user_id is not None:
        parts.append(f"user:{user_id}")
    digest = hashlib.sha256(unique_identifier.encode("utf-8")).hexdigest()[:32]
    return ":".join([*parts, digest])


async def invalidate_namespace_for_tenant(self, tenant_id: UUID, namespace: str) -> int:
    if self.redis_client is None:
        raise RuntimeError("Redis client not connected")
    pattern = f"tenant:{tenant_id}:{namespace}:*"
    deleted, batch = 0, []
    async for key in self.redis_client.scan_iter(match=pattern, count=500):
        batch.append(key)
        if len(batch) >= 500:
            deleted += await self.redis_client.unlink(*batch)
            batch.clear()
    if batch:
        deleted += await self.redis_client.unlink(*batch)
    return deleted


def generate_etag(data: dict[str, Any]) -> str:
    data_str = json.dumps(data, sort_keys=True, default=str)  # UUID/datetime-safe
    return f'"{hashlib.sha256(data_str.encode("utf-8")).hexdigest()[:12]}"'