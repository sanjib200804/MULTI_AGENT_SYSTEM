import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
SB_MGR_DIR = ROOT / "backend" / "services" / "sandbox_manager"
if str(SB_MGR_DIR) not in sys.path:
    sys.path.insert(0, str(SB_MGR_DIR))

from app.main import app
from app.runtime import SandboxRuntime


def test_sandbox_manager_requires_internal_token():
    client = TestClient(app)
    res = client.post("/sandboxes/create", json={"workspace_id": "ws1"})
    assert res.status_code == 401


def test_sandbox_manager_exec_and_destroy_with_valid_token(monkeypatch):
    monkeypatch.setenv("SANDBOX_MANAGER_TOKEN", "secret-tok")
    client = TestClient(app)
    fake_runtime = MagicMock(spec=SandboxRuntime)
    fake_runtime.exec.return_value = {"ok": True, "exit_code": 0, "stdout": "hi\n", "stderr": "", "mode": "daemon"}
    fake_runtime.destroy.return_value = {"ok": True, "destroyed": True}

    with patch("app.main._runtime", fake_runtime):
        exec_res = client.post(
            "/sandboxes/ws1/exec",
            headers={"X-Sandbox-Token": "secret-tok"},
            json={"command": "echo hi"},
        )
        assert exec_res.status_code == 200
        assert exec_res.json()["stdout"] == "hi\n"

        del_res = client.delete("/sandboxes/ws1", headers={"X-Sandbox-Token": "secret-tok"})
        assert del_res.status_code == 200
        assert del_res.json()["destroyed"] is True
