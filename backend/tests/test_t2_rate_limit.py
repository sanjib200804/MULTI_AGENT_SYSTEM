import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
GATEWAY_DIR = ROOT / "backend" / "getaway"
if str(GATEWAY_DIR) not in sys.path:
    sys.path.insert(0, str(GATEWAY_DIR))

from app.middlewares.rate_limit import RateLimitMiddleware, check_rate_limit


class FakeRedis:
    """Minimal async sorted-set fake for sliding-window rate limiter tests."""

    def __init__(self):
        self.sets: dict[str, dict[str, float]] = {}
        self.ttls: dict[str, int] = {}

    async def zremrangebyscore(self, key: str, min_score: float, max_score: float):
        zset = self.sets.get(key, {})
        for member in [m for m, s in zset.items() if min_score <= s <= max_score]:
            del zset[member]

    async def zcard(self, key: str) -> int:
        return len(self.sets.get(key, {}))

    async def zrange(self, key: str, start: int, end: int, withscores: bool = False):
        items = sorted(self.sets.get(key, {}).items(), key=lambda kv: kv[1])
        sliced = items[start : None if end == -1 else end + 1]
        return sliced if withscores else [m for m, _ in sliced]

    async def zadd(self, key: str, mapping: dict[str, float]):
        self.sets.setdefault(key, {}).update(mapping)

    async def expire(self, key: str, ttl: int):
        self.ttls[key] = ttl


@pytest.mark.asyncio
async def test_check_rate_limit_allows_then_blocks_with_retry_after():
    fake = FakeRedis()
    for i in range(3):
        allowed, retry_after = await check_rate_limit(fake, "u1", max_req=3, window_s=60, now=100.0 + i)
        assert allowed is True
        assert retry_after == 0

    allowed, retry_after = await check_rate_limit(fake, "u1", max_req=3, window_s=60, now=110.0)
    assert allowed is False
    assert retry_after == 50


@pytest.mark.asyncio
async def test_check_rate_limit_slides_window_forward():
    fake = FakeRedis()
    for i in range(2):
        allowed, _ = await check_rate_limit(fake, "u2", max_req=2, window_s=60, now=100.0 + i)
        assert allowed is True

    # At t=165, the oldest entry (t=100) has expired out of the 60s window.
    allowed, retry_after = await check_rate_limit(fake, "u2", max_req=2, window_s=60, now=165.0)
    assert allowed is True
    assert retry_after == 0


def test_middleware_returns_429_and_fails_open_on_redis_error():
    app = FastAPI()
    app.add_middleware(RateLimitMiddleware)

    @app.post("/api/auth/login")
    async def login():
        return {"ok": True}

    client = TestClient(app)

    fake = FakeRedis()
    with (
        patch("app.middlewares.rate_limit._get_redis_client", return_value=fake),
        patch("app.middlewares.rate_limit.RATE_LIMIT_RULES", [("/api/auth/login", 2, 60)]),
    ):
        assert client.post("/api/auth/login").status_code == 200
        assert client.post("/api/auth/login").status_code == 200
        blocked = client.post("/api/auth/login")
        assert blocked.status_code == 429
        assert "Retry-After" in blocked.headers

    # Fail open when Redis is unreachable
    def _boom():
        raise ConnectionError("redis down")

    with patch("app.middlewares.rate_limit._get_redis_client", side_effect=_boom):
        assert client.post("/api/auth/login").status_code == 200
