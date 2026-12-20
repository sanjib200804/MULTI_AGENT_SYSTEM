import os
import sys
import types
from pathlib import Path
from unittest.mock import MagicMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
AGENT_SERVICE = ROOT / "backend" / "services" / "agent"
AGENT_APP = AGENT_SERVICE / "app"
for p in (str(AGENT_SERVICE), str(AGENT_APP)):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault("CHAT_SERVICE", "http://localhost:8002")
os.environ.setdefault("AUTH_SERVICE", "http://localhost:8001")

# Stub shared.redis.rediss
fake_shared = types.ModuleType("shared")
fake_redis_pkg = types.ModuleType("shared.redis")
fake_rediss_mod = types.ModuleType("shared.redis.rediss")
fake_rediss_mod.redis_client = MagicMock()
sys.modules.setdefault("shared", fake_shared)
sys.modules.setdefault("shared.redis", fake_redis_pkg)
sys.modules.setdefault("shared.redis.rediss", fake_rediss_mod)

from app.routes.agent_route import STEER_QUEUES, STOPPED_RUNS, router


def test_stop_and_steer_endpoints():
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    STOPPED_RUNS.clear()
    STEER_QUEUES.clear()

    res = client.post("/agent/runs/run_1/stop", headers={"x-user-id": "u1"})
    assert res.status_code == 200
    assert "run_1" in STOPPED_RUNS

    steer_res = client.post(
        "/agent/runs/run_2/steer",
        headers={"x-user-id": "u1"},
        json={"instruction": "Focus on tests first"},
    )
    assert steer_res.status_code == 200
    assert steer_res.json()["queued"] == 1
    assert STEER_QUEUES["run_2"] == ["Focus on tests first"]
