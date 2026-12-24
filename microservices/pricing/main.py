import asyncio

import grpc

from contracts.catalog.client import CatalogClient
from contracts.catalog.config import settings as catalog_settings
from contracts.pricing.config import settings as pricing_settings
from contracts.pricing.v1 import pricing_pb2_grpc

from .grpc_service import PricingService


async def serve():
    catalog_client = CatalogClient(target=catalog_settings.catalog_server_url)

    server = grpc.aio.server()

    pricing_service = PricingService(catalog_client=catalog_client)

    # Register server
    pricing_pb2_grpc.add_PricingServiceServicer_to_server(pricing_service, server)

    server.add_insecure_port(pricing_settings.pricing_server_url)

    try:
        await server.start()
        await server.wait_for_termination()
    finally:
        await server.stop(grace=5)
        await catalog_client.close_channel()


if __name__ == "__main__":
    asyncio.run(serve())
