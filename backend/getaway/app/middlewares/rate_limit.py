import time
from collections import defaultdict, deque

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

# Sliding-window limits: (max_requests, window_seconds)
RATE_LIMIT_RULES = [
    ("/api/auth/login", 20, 60),
    ("/api/agent/stream", 30, 60),
    ("/api/agent/", 30, 60),
]

_hits: dict[str, deque[float]] = defaultdict(deque)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Lightweight sliding-window rate limiter for auth and agent endpoints."""

    async def dispatch(self, request: Request, call_next):
        if request.method == "OPTIONS":
            return await call_next(request)

        path = request.url.path
        matched_rule = None
        for prefix, max_req, window_s in RATE_LIMIT_RULES:
            if path.startswith(prefix):
                matched_rule = (prefix, max_req, window_s)
                break

        if not matched_rule:
            return await call_next(request)

        prefix, max_req, window_s = matched_rule
        user_id = getattr(request.state, "user_id", None)
        client_ip = request.client.host if request.client else "unknown"
        key = f"{prefix}:{user_id or client_ip}"

        now = time.monotonic()
        cutoff = now - window_s
        bucket = _hits[key]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()

        if len(bucket) >= max_req:
            retry_after = max(1, int(window_s - (now - bucket[0])))
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Rate limit exceeded. Please slow down and try again.",
                    "retry_after_seconds": retry_after,
                },
                headers={"Retry-After": str(retry_after)},
            )

        bucket.append(now)
        return await call_next(request)
