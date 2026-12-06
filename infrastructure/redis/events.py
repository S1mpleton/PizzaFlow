import json
from collections.abc import AsyncIterator

from redis.asyncio import Redis


class Events:
    def __init__(self, client: Redis):
        self.client = client

    async def subscribe(
        self,
        channel_key: str,
    ) -> AsyncIterator[dict]:

        async with self.client.pubsub() as pubsub:
            await pubsub.subscribe(channel_key)

            async for message in pubsub.listen():
                yield {
                    **message,
                    "data": json.loads(str(message["data"]))
                }

    async def publish(self, channel_key: str, data: dict) -> None:
        await self.client.publish(
            channel_key,
            json.dumps(data)
        )
