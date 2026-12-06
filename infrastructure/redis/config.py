import redis.asyncio as redis
from pydantic_settings import BaseSettings, SettingsConfigDict


class RedisSettings(BaseSettings):
    redis_url: str = "redis://127.0.0.1:6379"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

settings = RedisSettings()
