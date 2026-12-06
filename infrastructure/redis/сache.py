from redis.asyncio import Redis


class RedisCache:
    def __init__(self, client: Redis):
        self.client = client

    async def set(
        self,
        key: str,
        value: str,
        ttl: int = 300
    ) -> None:
        await self.client.set(key, value, ex=ttl)

    async def get(self, key: str) -> str | bytes | None:
        return await self.client.get(key)

    async def delete(self, key: str) -> None:
        await self.client.delete(key)