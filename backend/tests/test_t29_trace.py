import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

ROOT = Path(__file__).resolve().parents[2]
CHAT_DIR = ROOT / "backend" / "services" / "chat"
if str(CHAT_DIR) not in sys.path:
    sys.path.insert(0, str(CHAT_DIR))


def test_get_run_trace_returns_ordered_spans_for_owner():
    mock_db = MagicMock()
    with patch("sqlalchemy.create_engine") as mock_eng:
        mock_eng.return_value = MagicMock()
        from app.database.database import get_db
        from app.routes.chat_router import router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: mock_db
    client = TestClient(app)

    assert client.get("/chat/runs/run_1/trace").status_code == 401

    fake_run = MagicMock(
        run_id="run_1",
        conversation_id=uuid4(),
        status="completed",
        model="openai",
        input_tokens=5,
        output_tokens=10,
        cost_usd=0.0,
    )
    fake_span = MagicMock(
        id=uuid4(),
        status="ok",
        duration_ms=4.2,
        args_json={"path": "a.py"},
        result_json={"ok": True},
        created_at=datetime.now(timezone.utc),
    )
    fake_span.name = "read_file"
    mock_db.query.return_value.filter.return_value.first.return_value = fake_run
    mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [fake_span]

    with patch("app.routes.chat_router.ConversationService") as mock_conv_cls:
        mock_conv_cls.return_value.get_conversation.return_value = MagicMock()
        res = client.get("/chat/runs/run_1/trace", headers={"X-User-Id": str(uuid4())})
    assert res.status_code == 200
    assert res.json()["spans"][0]["name"] == "read_file"
