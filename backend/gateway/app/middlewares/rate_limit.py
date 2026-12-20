import logging
import os
import time
import uuid

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("gateway.rate_limit")

# Sliding-window limits: (prefix, max_requests, window_seconds)
RATE_LIMIT_RULES = [
    ("/api/auth/login", 20, 60),
    ("/api/agent/stream", 30, 60),
    ("/api/agent/", 30, 60),
]

_redis_client = None


def _get_redis_client():
    """Lazily create an async Redis client using REDIS_URL."""
    global _redis_client
    if _redis_client is not None:
        return _redis_client

    import redis.asyncio as aioredis

    redis_url = os.getenv("REDIS_URL")
    if not redis_url:
        try:
            from app.core.config import settings
            redis_url = settings.REDIS_URL
        except Exception:
            redis_url = "redis://localhost:6379"

    _redis_client = aioredis.from_url(
        redis_url,
        decode_responses=True,
        socket_connect_timeout=2,
        socket_timeout=2,
    )
    return _redis_client


async def check_rate_limit(
    redis_client,
    key: str,
    max_req: int,
    window_s: int,
    now: float | None = None,
) -> tuple[bool, int]:
    """
    Redis sorted-set sliding-window check.
    Returns (allowed, retry_after_seconds).
    """
    current = now if now is not None else time.time()
    cutoff = current - window_s
    redis_key = f"ratelimit:{key}"

    await redis_client.zremrangebyscore(redis_key, 0, cutoff)
    count = await redis_client.zcard(redis_key)

    if count >= max_req:
        oldest = await redis_client.zrange(redis_key, 0, 0, withscores=True)
        if oldest:
            oldest_ts = float(oldest[0][1])
            retry_after = max(1, int(window_s - (current - oldest_ts)))
        else:
            retry_after = window_s
        return False, retry_after

    member = f"{current}:{uuid.uuid4().hex[:8]}"
    await redis_client.zadd(redis_key, {member: current})
    await redis_client.expire(redis_key, window_s + 5)
    return True, 0


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Redis-backed sliding-window rate limiter for auth and agent endpoints."""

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

        try:
            client = _get_redis_client()
            allowed, retry_after = await check_rate_limit(
                redis_client=client,
                key=key,
                max_req=max_req,
                window_s=window_s,
            )
        except Exception as err:
            # Fail open on transient Redis outage, but log explicitly.
            logger.warning("Rate limiter Redis unavailable for key=%s: %s", key, err)
            return await call_next(request)

        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Rate limit exceeded. Please slow down and try again.",
                    "retry_after_seconds": retry_after,
                },
                headers={"Retry-After": str(retry_after)},
            )

        return await call_next(request)
