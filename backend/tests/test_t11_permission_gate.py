import json
import os
import sys
import types
from pathlib import Path
from unittest.mock import MagicMock, patch

from langchain_core.messages import AIMessage

ROOT = Path(__file__).resolve().parents[2]
AGENT_SERVICE = ROOT / "backend" / "services" / "agent"
AGENT_APP = AGENT_SERVICE / "app"
for p in (str(AGENT_SERVICE), str(AGENT_APP)):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault("CHAT_SERVICE", "http://localhost:8002")
os.environ.setdefault("AUTH_SERVICE", "http://localhost:8001")

fake_shared = types.ModuleType("shared")
fake_redis_pkg = types.ModuleType("shared.redis")
fake_rediss_mod = types.ModuleType("shared.redis.rediss")
fake_rediss_mod.redis_client = MagicMock()
sys.modules.setdefault("shared", fake_shared)
sys.modules.setdefault("shared.redis", fake_redis_pkg)
sys.modules.setdefault("shared.redis.rediss", fake_rediss_mod)

from workflows.react_graph import after_permission_gate, permission_gate


def test_permission_gate_allows_safe_tools_without_interrupt():
    state = {
        "user_id": "u1",
        "messages": [AIMessage(content="", tool_calls=[{"id": "c1", "name": "read_file", "args": {"path": "a.py"}}])],
    }
    with patch("workflows.react_graph.interrupt") as mock_int:
        out = permission_gate(state)
    mock_int.assert_not_called()
    assert out["status"] == "approved_tools"
    assert after_permission_gate(out) == "tools"


def test_permission_gate_interrupts_mutating_tool_and_handles_reject():
    state = {
        "user_id": "u1",
        "messages": [AIMessage(content="", tool_calls=[{"id": "c2", "name": "write_file", "args": {"path": "a.py"}}])],
    }
    with patch("workflows.react_graph.interrupt", return_value="reject") as mock_int:
        out = permission_gate(state)
    mock_int.assert_called_once()
    assert out["status"] == "rejected_tool"
    assert after_permission_gate(out) == "model"
    payload = json.loads(out["messages"][0].content)
    assert payload["rejected"] is True
