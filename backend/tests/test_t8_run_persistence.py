import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

ROOT = Path(__file__).resolve().parents[2]
CHAT_SERVICE_DIR = ROOT / "backend" / "services" / "chat"
if str(CHAT_SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(CHAT_SERVICE_DIR))


@pytest.fixture
def chat_client_and_db():
    mock_db = MagicMock()
    with patch("sqlalchemy.create_engine") as mock_engine:
        mock_engine.return_value = MagicMock()
        from app.database.database import get_db
        from app.routes.chat_router import router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: mock_db
    return TestClient(app), mock_db


def test_create_agent_run_requires_auth(chat_client_and_db):
    client, _ = chat_client_and_db
    res = client.post(
        "/chat/runs",
        json={"run_id": "run_1", "conversation_id": str(uuid4()), "model": "openai"},
    )
    assert res.status_code == 401


def test_create_agent_run_forbids_non_owner(chat_client_and_db):
    client, _ = chat_client_and_db
    with patch("app.routes.chat_router.ConversationService") as mock_conv_cls:
        mock_conv_cls.return_value.get_conversation.side_effect = PermissionError("forbidden")
        res = client.post(
            "/chat/runs",
            headers={"X-User-Id": str(uuid4())},
            json={"run_id": "run_1", "conversation_id": str(uuid4()), "model": "openai"},
        )
    assert res.status_code == 403


def test_create_agent_run_and_tool_call_succeeds_for_owner(chat_client_and_db):
    client, mock_db = chat_client_and_db
    conv_id = uuid4()
    user_id = uuid4()

    with patch("app.routes.chat_router.ConversationService") as mock_conv_cls:
        mock_conv_cls.return_value.get_conversation.return_value = MagicMock()
        res = client.post(
            "/chat/runs",
            headers={"X-User-Id": str(user_id)},
            json={"run_id": "run_abc", "conversation_id": str(conv_id), "model": "openai"},
        )
    assert res.status_code == 201
    assert res.json()["run_id"] == "run_abc"
    assert mock_db.add.called
    assert mock_db.commit.called

    with patch("app.routes.chat_router.ConversationService") as mock_conv_cls:
        mock_conv_cls.return_value.get_conversation.return_value = MagicMock()
        tc_res = client.post(
            "/chat/runs/run_abc/tool-calls",
            headers={"X-User-Id": str(user_id)},
            json={
                "conversation_id": str(conv_id),
                "name": "read_file",
                "status": "ok",
                "duration_ms": 12.5,
            },
        )
    assert tc_res.status_code == 201
    assert tc_res.json()["name"] == "read_file"


def test_list_conversation_runs_returns_runs_for_owner(chat_client_and_db):
    client, mock_db = chat_client_and_db
    conv_id = uuid4()
    fake_run = MagicMock()
    fake_run.id = uuid4()
    fake_run.run_id = "run_xyz"
    fake_run.status = "completed"
    fake_run.model = "openai"
    fake_run.input_tokens = 10
    fake_run.output_tokens = 20
    fake_run.cost_usd = 0.0
    fake_run.started_at = datetime.now(timezone.utc)
    fake_run.finished_at = datetime.now(timezone.utc)

    mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [fake_run]

    with patch("app.routes.chat_router.ConversationService") as mock_conv_cls:
        mock_conv_cls.return_value.get_conversation.return_value = MagicMock()
        res = client.get(
            f"/chat/conversations/{conv_id}/runs",
            headers={"X-User-Id": str(uuid4())},
        )
    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["run_id"] == "run_xyz"
