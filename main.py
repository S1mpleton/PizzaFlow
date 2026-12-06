from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

import redis.asyncio as redis
from infrastructure.redis.config import settings as redis_settings

from api import router_api
from infrastructure.database.config import create_db_and_tables
from infrastructure.storage.s3 import S3Storage

from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(lifespan_app: FastAPI):
    create_db_and_tables()

    lifespan_app.state.s3_storage = S3Storage()

    lifespan_app.state.redis_client = redis.from_url(
        url=redis_settings.redis_url,
        decode_responses=True
    )

    try:
        await lifespan_app.state.redis_client.ping()

        yield

    finally:
        lifespan_app.state.s3_storage.close()

        await lifespan_app.state.redis_client.close()


app = FastAPI(lifespan=lifespan)
app.include_router(router_api)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["Authorization"],
)



if __name__ == '__main__':
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
