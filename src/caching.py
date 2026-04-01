import hashlib
import json
import redis
from redis import asyncio as aioredis
from src.config import cache_config

class SecureCache:
    def __init__(self):
        self.enabled = cache_config.enabled
        self.ttl = cache_config.ttl_seconds
        self.max_entries = cache_config.max_entries
        self.redis = aioredis.Redis(
            host=cache_config.redis_host,
            port=cache_config.redis_port,
            db=cache_config.redis_db,
            decode_responses=False
        )

    def _get_cache_key(self, prompt: str, model_params: dict) -> str:
        data = json.dumps({"prompt": prompt, **model_params}, sort_keys=True)
        return hashlib.sha256(data.encode()).hexdigest()

    async def get(self, prompt: str, model_params: dict) -> str | None:
        if not self.enabled:
            return None
        key = self._get_cache_key(prompt, model_params)
        value = await self.redis.get(key)
        return value.decode("utf-8") if value else None

    async def set(self, prompt: str, model_params: dict, response: str):
        if not self.enabled:
            return
        key = self._get_cache_key(prompt, model_params)
        await self.redis.setex(key, self.ttl, response)
        await self._enforce_max_entries()

    async def _enforce_max_entries(self):
        keys = await self.redis.keys("*")
        if len(keys) > self.max_entries:
            await self.redis.delete(*keys[:len(keys)-self.max_entries])

    async def clear(self):
        await self.redis.flushdb()

cache = SecureCache()