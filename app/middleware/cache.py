from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import json
import hashlib

class CacheMiddleware(BaseHTTPMiddleware):
    """Simple in-memory cache for GET requests"""
    
    def __init__(self, app):
        super().__init__(app)
        self.cache = {}
        self.cache_duration = 60  # 60 seconds
    
    async def dispatch(self, request: Request, call_next):
        # Only cache GET requests
        if request.method != "GET":
            return await call_next(request)
        
        # Create cache key
        cache_key = hashlib.md5(
            f"{request.url.path}{request.url.query}".encode()
        ).hexdigest()
        
        # Check cache
        if cache_key in self.cache:
            cached_response, timestamp = self.cache[cache_key]
            if (datetime.utcnow() - timestamp).seconds < self.cache_duration:
                return cached_response
        
        # Process request
        response = await call_next(request)
        
        # Cache successful responses
        if response.status_code == 200:
            self.cache[cache_key] = (response, datetime.utcnow())
        
        return response