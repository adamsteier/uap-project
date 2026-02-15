"""Rate limiting middleware using in-memory sliding window.

For production, replace with Redis-backed sliding window.
"""

import time
from collections import defaultdict

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config import settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Sliding window rate limiter per API key or IP."""

    def __init__(self, app, max_requests: int | None = None, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests or settings.rate_limit_per_minute
        self.window_seconds = window_seconds
        # In-memory store: key -> list of timestamps
        # For production, use Redis ZRANGEBYSCORE
        self._requests: dict[str, list[float]] = defaultdict(list)

    def _get_key(self, request: Request) -> str:
        """Extract rate limit key: API key prefix or client IP."""
        api_key = request.headers.get("X-API-Key", "")
        if api_key:
            return f"ratelimit:{api_key[:12]}"
        client_ip = request.client.host if request.client else "unknown"
        return f"ratelimit:ip:{client_ip}"

    def _cleanup(self, key: str, now: float) -> None:
        """Remove timestamps outside the current window."""
        cutoff = now - self.window_seconds
        self._requests[key] = [t for t in self._requests[key] if t > cutoff]

    async def dispatch(self, request: Request, call_next) -> Response:
        # Skip rate limiting for health checks and discovery
        if request.url.path in ("/health", "/llms.txt", "/.well-known/ai-plugin.json"):
            return await call_next(request)

        key = self._get_key(request)
        now = time.monotonic()

        self._cleanup(key, now)

        if len(self._requests[key]) >= self.max_requests:
            return JSONResponse(
                status_code=429,
                content={
                    "status": "error",
                    "error": {
                        "code": "RATE_LIMITED",
                        "message": f"Rate limit exceeded. Max {self.max_requests} requests per {self.window_seconds}s.",
                    },
                },
                headers={"Retry-After": str(self.window_seconds)},
            )

        self._requests[key].append(now)

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(
            max(0, self.max_requests - len(self._requests[key]))
        )
        return response
