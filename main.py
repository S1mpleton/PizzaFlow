from contextlib import asynccontextmanager

import grpc
import redis.asyncio as redis
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import router_api
from api.exceptions.grpc import grpc_exception_handler
from contracts.catalog.client import CatalogClient
from contracts.catalog.config import settings as catalog_client_settings
from contracts.pricing.client import PricingClient
from contracts.pricing.config import settings as pricing_client_settings
from infrastructure.database.config import create_db_and_tables
from infrastructure.redis.config import settings as redis_settings
from infrastructure.storage.s3 import S3Storage


@asynccontextmanager
async def lifespan(lifespan_app: FastAPI):
    create_db_and_tables()

    lifespan_app.state.s3_storage = S3Storage()

    lifespan_app.state.redis_client = redis.from_url(
        url=redis_settings.redis_url, decode_responses=True
    )

    lifespan_app.state.catalog_client = CatalogClient(
        catalog_client_settings.catalog_server_url
    )

    lifespan_app.state.pricing_client = PricingClient(
        pricing_client_settings.pricing_server_url
    )

    try:
        await lifespan_app.state.redis_client.ping()
        yield

    finally:
        lifespan_app.state.s3_storage.close()

        await lifespan_app.state.redis_client.close()

        await lifespan_app.state.catalog_client.close_channel()

        await lifespan_app.state.pricing_client.close_channel()


app = FastAPI(lifespan=lifespan)

app.add_exception_handler(
    grpc.aio.AioRpcError,
    grpc_exception_handler,
)


app.include_router(router_api)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Authorization"],
)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
