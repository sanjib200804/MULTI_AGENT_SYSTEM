import sys
import types
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

fake_shared = types.ModuleType("shared")
fake_redis_pkg = types.ModuleType("shared.redis")
fake_rediss_mod = types.ModuleType("shared.redis.rediss")
fake_rediss_mod.redis_client = MagicMock()
sys.modules.setdefault("shared", fake_shared)
sys.modules.setdefault("shared.redis", fake_redis_pkg)
sys.modules.setdefault("shared.redis.rediss", fake_rediss_mod)

from tools import get_tool_risk
from workflows.react_graph import get_all_active_tools


@pytest.mark.asyncio
async def test_get_all_active_tools_merges_mcp_tools_and_defaults_to_mutating_risk():
    fake_mcp_tool = MagicMock()
    fake_mcp_tool.name = "mcp_github_list_issues"

    with patch("workflows.react_graph.load_mcp_tools", new=AsyncMock(return_value=[fake_mcp_tool])):
        tools = await get_all_active_tools()

    names = [getattr(t, "name", "") for t in tools]
    assert "mcp_github_list_issues" in names
    assert get_tool_risk("mcp_github_list_issues") == "mutating"
