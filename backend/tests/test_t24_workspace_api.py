import os
import shutil
import sys
import tempfile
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

fake_shared = types.ModuleType("shared")
fake_redis_pkg = types.ModuleType("shared.redis")
fake_rediss_mod = types.ModuleType("shared.redis.rediss")
fake_rediss_mod.redis_client = MagicMock()
sys.modules.setdefault("shared", fake_shared)
sys.modules.setdefault("shared.redis", fake_redis_pkg)
sys.modules.setdefault("shared.redis.rediss", fake_rediss_mod)

import sandbox.manager as mgr_mod
import tools.workspace as ws_mod
from app.routes.agent_route import router
from sandbox.manager import SandboxManager


def test_workspace_file_endpoints_roundtrip():
    tmp = tempfile.mkdtemp()
    try:
        mgr = SandboxManager(base_dir=Path(tmp))
        mgr_mod.sandbox_manager = mgr
        ws_mod.sandbox_manager = mgr

        app = FastAPI()
        app.include_router(router)
        client = TestClient(app)

        put_res = client.put(
            "/agent/workspaces/t24_ws/file",
            headers={"x-user-id": "u1"},
            json={"path": "main.py", "content": "print('hi')\n"},
        )
        assert put_res.status_code == 200
        assert put_res.json()["ok"] is True

        list_res = client.get("/agent/workspaces/t24_ws/files", headers={"x-user-id": "u1"})
        assert list_res.status_code == 200
        assert "main.py" in list_res.json()["files"]

        get_res = client.get("/agent/workspaces/t24_ws/file?path=main.py", headers={"x-user-id": "u1"})
        assert get_res.status_code == 200
        assert "print('hi')" in get_res.json()["content"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
