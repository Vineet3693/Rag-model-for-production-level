"""
Rate Limiting Middleware
Implements rate limiting using Redis
"""
import time
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Dict, Optional
import redis.asyncio as redis


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware using sliding window algorithm
    """
    
    def __init__(
        self,
        app,
        redis_url: str = "redis://localhost:6379",
        max_requests: int = 60,
        window_seconds: int = 60
    ):
        super().__init__(app)
        self.redis_url = redis_url
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._redis: Optional[redis.Redis] = None
    
    async def _get_redis(self) -> redis.Redis:
        if self._redis is None:
            self._redis = redis.from_url(self.redis_url)
        return self._redis
    
    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health checks
        if request.url.path == "/health":
            return await call_next(request)
        
        client_ip = request.client.host
        user_id = getattr(request.state, 'user', {}).get('uid', client_ip)
        key = f"rate_limit:{user_id}"
        
        try:
            r = await self._get_redis()
            current_time = time.time()
            window_start = current_time - self.window_seconds
            
            # Remove old entries outside the window
            await r.zremrangebyscore(key, 0, window_start)
            
            # Count requests in current window
            request_count = await r.zcard(key)
            
            if request_count >= self.max_requests:
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "detail": "Rate limit exceeded",
                        "retry_after": int(self.window_seconds)
                    }
                )
            
            # Add current request to the window
            await r.zadd(key, {f"{current_time}": current_time})
            await r.expire(key, self.window_seconds * 2)
            
            response = await call_next(request)
            response.headers["X-RateLimit-Limit"] = str(self.max_requests)
            response.headers["X-RateLimit-Remaining"] = str(self.max_requests - request_count - 1)
            
            return response
            
        except Exception as e:
            # If Redis fails, allow the request but log the error
            print(f"Rate limiting error: {e}")
            return await call_next(request)


def get_rate_limit_deps(
    max_requests: int = 60,
    window_seconds: int = 60
) -> dict:
    """
    Get rate limit configuration dependencies
    """
    return {
        "max_requests": max_requests,
        "window_seconds": window_seconds
    }
