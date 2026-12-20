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
def chat_client():
    # Import chat_router cleanly without connecting to Postgres
    with patch("sqlalchemy.create_engine") as mock_engine:
        mock_engine.return_value = MagicMock()
        from app.database.database import get_db
        from app.routes.chat_router import router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: MagicMock()
    return TestClient(app)


def _fake_message(conversation_id):
    msg = MagicMock()
    msg.id = uuid4()
    msg.conversation_id = conversation_id
    msg.role = "user"
    msg.content = "hello"
    msg.agent_name = None
    msg.message_type = "text"
    msg.model_name = None
    msg.token_usage = None
    msg.images = []
    msg.artifacts = []
    msg.created_at = datetime.now(timezone.utc)
    return msg


def test_save_message_requires_x_user_id(chat_client):
    res = chat_client.post(
        "/chat/save-message",
        json={"conversationId": str(uuid4()), "role": "user", "content": "hi"},
    )
    assert res.status_code == 401


def test_save_message_rejects_invalid_x_user_id(chat_client):
    res = chat_client.post(
        "/chat/save-message",
        headers={"X-User-Id": "not-a-uuid"},
        json={"conversationId": str(uuid4()), "role": "user", "content": "hi"},
    )
    assert res.status_code == 401


def test_save_message_forbids_non_owner(chat_client):
    with patch("app.routes.chat_router.ConversationService") as mock_conv_cls:
        mock_conv_cls.return_value.get_conversation.side_effect = PermissionError(
            "You don't have access to this conversation"
        )
        res = chat_client.post(
            "/chat/save-message",
            headers={"X-User-Id": str(uuid4())},
            json={"conversationId": str(uuid4()), "role": "user", "content": "hi"},
        )
    assert res.status_code == 403


def test_save_message_allows_owner(chat_client):
    conv_id = uuid4()
    user_id = uuid4()
    with (
        patch("app.routes.chat_router.ConversationService") as mock_conv_cls,
        patch("app.routes.chat_router.MessageRepository") as mock_repo_cls,
    ):
        mock_conv_cls.return_value.get_conversation.return_value = MagicMock()
        mock_repo_cls.return_value.create.return_value = _fake_message(conv_id)
        res = chat_client.post(
            "/chat/save-message",
            headers={"X-User-Id": str(user_id)},
            json={"conversationId": str(conv_id), "role": "user", "content": "hello"},
        )
    assert res.status_code == 201
    assert res.json()["content"] == "hello"


def test_get_messages_requires_x_user_id(chat_client):
    res = chat_client.get(f"/chat/get-messages/{uuid4()}")
    assert res.status_code == 401


def test_get_messages_forbids_non_owner(chat_client):
    with patch("app.routes.chat_router.ConversationService") as mock_conv_cls:
        mock_conv_cls.return_value.get_conversation.side_effect = PermissionError(
            "You don't have access to this conversation"
        )
        res = chat_client.get(
            f"/chat/get-messages/{uuid4()}",
            headers={"X-User-Id": str(uuid4())},
        )
    assert res.status_code == 403


def test_get_messages_returns_404_when_missing(chat_client):
    with patch("app.routes.chat_router.ConversationService") as mock_conv_cls:
        mock_conv_cls.return_value.get_conversation.side_effect = ValueError(
            "Conversation not found"
        )
        res = chat_client.get(
            f"/chat/get-messages/{uuid4()}",
            headers={"X-User-Id": str(uuid4())},
        )
    assert res.status_code == 404


def test_get_messages_allows_owner(chat_client):
    conv_id = uuid4()
    user_id = uuid4()
    with (
        patch("app.routes.chat_router.ConversationService") as mock_conv_cls,
        patch("app.routes.chat_router.MessageService") as mock_msg_cls,
    ):
        mock_conv_cls.return_value.get_conversation.return_value = MagicMock()
        mock_msg_cls.return_value.message_repository.get_by_conversation_id.return_value = [
            _fake_message(conv_id)
        ]
        res = chat_client.get(
            f"/chat/get-messages/{conv_id}",
            headers={"X-User-Id": str(user_id)},
        )
    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["content"] == "hello"
