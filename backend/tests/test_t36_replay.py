import sys
import types
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

fake_shared = types.ModuleType("shared")
fake_redis_pkg = types.ModuleType("shared.redis")
fake_rediss_mod = types.ModuleType("shared.redis.rediss")
fake_rediss_mod.redis_client = MagicMock()
sys.modules.setdefault("shared", fake_shared)
sys.modules.setdefault("shared.redis", fake_redis_pkg)
sys.modules.setdefault("shared.redis.rediss", fake_rediss_mod)

from routes.replay_route import router


def test_list_checkpoints_and_fork_thread():
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    fake_snap = MagicMock()
    fake_snap.config = {"configurable": {"checkpoint_id": "cp_1"}}
    fake_snap.next = ("model",)
    fake_snap.values = {"iteration": 2}

    with (
        patch("routes.replay_route.react_graph.get_state_history", return_value=[fake_snap]),
        patch("routes.replay_route.react_graph.get_state", return_value=fake_snap),
        patch("routes.replay_route.react_graph.update_state") as mock_upd,
    ):
        res = client.get("/agent/threads/t1/checkpoints", headers={"x-user-id": "u1"})
        assert res.status_code == 200
        assert res.json()["checkpoints"][0]["checkpoint_id"] == "cp_1"

        fork_res = client.post(
            "/agent/threads/t1/fork",
            headers={"x-user-id": "u1"},
            json={"checkpoint_id": "cp_1", "new_thread_id": "t1_fork"},
        )
        assert fork_res.status_code == 200
        assert fork_res.json()["forked_thread_id"] == "t1_fork"
        mock_upd.assert_called_once()
