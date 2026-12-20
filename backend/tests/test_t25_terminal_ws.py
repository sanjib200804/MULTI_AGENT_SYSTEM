import shutil
import sys
import tempfile
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

import routes.terminal_ws as tws_mod
from sandbox.manager import SandboxManager


def test_terminal_websocket_echo_smoke():
    tmp = tempfile.mkdtemp()
    try:
        tws_mod.sandbox_manager = SandboxManager(base_dir=Path(tmp))
        app = FastAPI()
        app.include_router(tws_mod.router)
        client = TestClient(app)

        with client.websocket_connect("/agent/workspaces/t25_ws/terminal") as ws:
            ws.send_text("echo hello-ws")
            data = ws.receive_json()
            assert data["ok"] is True
            assert "hello-ws" in data["stdout"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
