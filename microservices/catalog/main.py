import asyncio
from contextlib import contextmanager

import grpc
import redis.asyncio as redis

from contracts.catalog.config import settings as catalog_settings
from contracts.catalog.v1 import catalog_pb2_grpc
from infrastructure.database.session import get_session
from infrastructure.redis.config import settings as redis_settings

from .grpc_service import CatalogService


async def serve():
    redis_client = redis.Redis.from_url(
        url=redis_settings.redis_url, decode_responses=True
    )

    session_factory = contextmanager(get_session)

    server = grpc.aio.server()

    catalog_service = CatalogService(
        redis_client=redis_client,
        session_factory=session_factory,
    )

    # Register server
    catalog_pb2_grpc.add_CatalogServiceServicer_to_server(catalog_service, server)

    server.add_insecure_port(catalog_settings.catalog_server_url)

    try:
        await server.start()
        await server.wait_for_termination()
    finally:
        await server.stop(grace=5)
        await redis_client.aclose()


if __name__ == "__main__":
    asyncio.run(serve())
