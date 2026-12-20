import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
CHAT_DIR = ROOT / "backend" / "services" / "chat"
for p in (str(AGENT_APP), str(CHAT_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.routes.collab_ws import router as collab_router
from plugins.manifest import validate_plugin_manifest


def test_plugin_manifest_validation():
    m = validate_plugin_manifest({
        "id": "github-mcp",
        "name": "GitHub MCP",
        "kind": "mcp",
        "entrypoint": "npx @modelcontextprotocol/server-github",
    })
    assert m.enabled is True
    assert m.kind == "mcp"


def test_collab_websocket_broadcasts_between_peers():
    app = FastAPI()
    app.include_router(collab_router)
    client = TestClient(app)

    with client.websocket_connect("/chat/collab/c1") as ws1, client.websocket_connect("/chat/collab/c1") as ws2:
        ws1.send_json({"type": "comment", "text": "Looks good"})
        assert ws2.receive_json() == {"type": "comment", "text": "Looks good"}
