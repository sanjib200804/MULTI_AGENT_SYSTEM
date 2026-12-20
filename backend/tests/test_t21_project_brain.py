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

from workflows.reflection import extract_lessons


def test_project_memory_endpoints_require_auth_and_owner():
    mock_db = MagicMock()
    with patch("sqlalchemy.create_engine") as mock_eng:
        mock_eng.return_value = MagicMock()
        from app.database.database import get_db
        from app.routes.project_router import router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: mock_db
    client = TestClient(app)

    pid = uuid4()
    uid = uuid4()
    assert client.get(f"/chat/projects/{pid}/memories").status_code == 401

    fake_proj = MagicMock()
    fake_proj.user_id = uid
    mock_db.query.return_value.filter.return_value.first.return_value = fake_proj

    res = client.post(
        f"/chat/projects/{pid}/memories",
        headers={"X-User-Id": str(uid)},
        json={"kind": "lesson", "content": "Always run pytest"},
    )
    assert res.status_code == 201
    assert res.json()["content"] == "Always run pytest"


def test_extract_lessons_captures_repaired_run():
    lessons = extract_lessons(
        "Fix auth",
        verification_report={"status": "passed", "checks": [{"check": "pytest"}]},
        repair_attempts=1,
    )
    assert len(lessons) == 1
    assert "pytest" in lessons[0]["content"]
