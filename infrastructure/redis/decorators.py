from functools import wraps
from inspect import signature

from pydantic import TypeAdapter

from infrastructure.redis.cache import RedisCache


def cached(key_builder, response_type):
    adapter = TypeAdapter(response_type)

    def decorator(func):
        func_signature = signature(func)

        @wraps(func)
        async def wrapper(*args, **kwargs):
            bound = func_signature.bind(*args, **kwargs)
            bound.apply_defaults()

            params = bound.arguments

            cache = RedisCache(params["redis_client"])
            key = key_builder(params)

            cached_data = await cache.get(key=key)

            if cached_data is not None:
                return adapter.validate_json(cached_data)

            result = await func(*args, **kwargs)

            await cache.set(
                key=key,
                value=adapter.dump_json(result).decode(),
            )

            return result

        return wrapper

    return decorator
