import json
import os
import sys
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

from tools.git import git_clone


def test_git_clone_rejects_non_https():
    res = json.loads(git_clone.invoke({"workspace_id": "ws1", "repo_url": "file:///etc/passwd"}))
    assert res["ok"] is False
    assert "https://" in res["error"]


def test_fork_and_share_conversation_require_owner():
    mock_db = MagicMock()
    with patch("sqlalchemy.create_engine") as mock_eng:
        mock_eng.return_value = MagicMock()
        from app.database.database import get_db
        from app.routes.chat_router import router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: mock_db
    client = TestClient(app)

    cid = uuid4()
    uid = uuid4()
    assert client.post(f"/chat/conversations/{cid}/fork").status_code == 401

    with patch("app.routes.chat_router.ConversationService") as mock_conv_cls:
        mock_conv_cls.return_value.get_conversation.return_value = MagicMock(title="My Chat")
        mock_db.query.return_value.filter.return_value.all.return_value = []
        fork_res = client.post(f"/chat/conversations/{cid}/fork", headers={"X-User-Id": str(uid)})
        assert fork_res.status_code == 201
        assert "Fork:" in fork_res.json()["title"]

        share_res = client.post(f"/chat/conversations/{cid}/share", headers={"X-User-Id": str(uid)})
        assert share_res.status_code == 200
        assert share_res.json()["share_path"].startswith("/share/")
