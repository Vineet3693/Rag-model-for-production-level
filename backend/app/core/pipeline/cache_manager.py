"""
Cache Manager Module
Redis-based caching for RAG responses
"""
import json
import hashlib
from typing import Optional, Dict, Any
import redis.asyncio as redis


class CacheManager:
    """Manages response caching with Redis"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379", ttl: int = 3600):
        self.redis_url = redis_url
        self.ttl = ttl
        self._redis: Optional[redis.Redis] = None
    
    async def _get_redis(self) -> redis.Redis:
        if self._redis is None:
            self._redis = redis.from_url(self.redis_url)
        return self._redis
    
    def _generate_key(self, query: str, user_uid: str = "") -> str:
        key_string = f"{user_uid}:{query}"
        return f"cache:{hashlib.md5(key_string.encode()).hexdigest()}"
    
    async def get(self, query: str, user_uid: str = "") -> Optional[Dict[str, Any]]:
        cache_key = self._generate_key(query, user_uid)
        r = await self._get_redis()
        cached = await r.get(cache_key)
        if cached:
            return json.loads(cached)
        return None
    
    async def set(self, query: str, response: Dict[str, Any], user_uid: str = "") -> bool:
        cache_key = self._generate_key(query, user_uid)
        r = await self._get_redis()
        await r.setex(cache_key, self.ttl, json.dumps(response))
        return True
    
    async def delete(self, query: str, user_uid: str = "") -> bool:
        cache_key = self._generate_key(query, user_uid)
        r = await self._get_redis()
        await r.delete(cache_key)
        return True
    
    async def clear_user_cache(self, user_uid: str) -> int:
        r = await self._get_redis()
        pattern = f"cache:*"
        keys = []
        async for key in r.scan_iter(match=pattern):
            keys.append(key)
        if keys:
            await r.delete(*keys)
        return len(keys)
