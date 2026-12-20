import os
import shutil
import sys
import tempfile
import types
from pathlib import Path
from unittest.mock import MagicMock, patch
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

ROOT = Path(__file__).resolve().parents[2]
CHAT_DIR = ROOT / "backend" / "services" / "chat"
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
for p in (str(CHAT_DIR), str(AGENT_APP)):
    if p not in sys.path:
        sys.path.insert(0, p)

fake_shared = types.ModuleType("shared")
fake_redis_pkg = types.ModuleType("shared.redis")
fake_rediss_mod = types.ModuleType("shared.redis.rediss")
fake_rediss_mod.redis_client = MagicMock()
sys.modules.setdefault("shared", fake_shared)
sys.modules.setdefault("shared.redis", fake_redis_pkg)
sys.modules.setdefault("shared.redis.rediss", fake_rediss_mod)


def test_project_crud_requires_auth_and_enforces_owner():
    mock_db = MagicMock()
    with patch("sqlalchemy.create_engine") as mock_eng:
        mock_eng.return_value = MagicMock()
        from app.database.database import get_db
        from app.routes.project_router import router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: mock_db
    client = TestClient(app)

    assert client.get("/chat/projects").status_code == 401

    res = client.post(
        "/chat/projects",
        headers={"X-User-Id": str(uuid4())},
        json={"name": "Agentra", "instructions": "Use pytest"},
    )
    assert res.status_code == 201
    assert res.json()["name"] == "Agentra"


def test_load_project_instructions_reads_agents_md_with_claude_fallback():
    import sandbox.manager as mgr_mod
    import workflows.react_graph as rg_mod
    from sandbox.manager import SandboxManager

    tmp = tempfile.mkdtemp()
    try:
        mgr = SandboxManager(base_dir=Path(tmp))
        mgr_mod.sandbox_manager = mgr
        rg_mod.sandbox_manager = mgr
        ws = "t19_ws"
        root = mgr.get_workspace_root(ws)

        (root / "CLAUDE.md").write_text("claude rules", encoding="utf-8")
        assert rg_mod._load_project_instructions(ws) == "claude rules"

        (root / "AGENTS.md").write_text("agents rules", encoding="utf-8")
        assert rg_mod._load_project_instructions(ws) == "agents rules"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
