import os
import sys
import types
from pathlib import Path
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT / "backend"
AGENT_APP = BACKEND_DIR / "services" / "agent" / "app"

sys.path.insert(0, str(AGENT_APP))

os.environ.setdefault("CHAT_SERVICE", "http://localhost:8002")
os.environ.setdefault("AUTH_SERVICE", "http://localhost:8001")

# Stub shared.redis.rediss so importing agent_service does not require live Redis
fake_shared = types.ModuleType("shared")
fake_redis_pkg = types.ModuleType("shared.redis")
fake_rediss_mod = types.ModuleType("shared.redis.rediss")
fake_rediss_mod.redis_client = MagicMock()
sys.modules.setdefault("shared", fake_shared)
sys.modules.setdefault("shared.redis", fake_redis_pkg)
sys.modules.setdefault("shared.redis.rediss", fake_rediss_mod)


def test_default_agent_mode_is_react(monkeypatch):
    monkeypatch.delenv("AGENT_MODE", raising=False)
    from core.settings import Settings
    from services.agent_service import _get_active_graph

    assert Settings().AGENT_MODE == "react"
    active_graph, is_react = _get_active_graph()
    assert is_react is True
    assert active_graph is not None


def test_legacy_agent_mode_selects_legacy_graph(monkeypatch):
    monkeypatch.setenv("AGENT_MODE", "legacy")
    from services.agent_service import _get_active_graph
    from workflows.graph import graph

    active_graph, is_react = _get_active_graph()
    assert is_react is False
    assert active_graph is graph
