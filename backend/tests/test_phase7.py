import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))


def test_format_sse_emits_valid_json_frame():
    from schemas.events import format_sse

    raw = format_sse("token", delta="hello")
    assert raw.startswith("data: ")
    assert raw.endswith("\n\n")
    payload = json.loads(raw[6:].strip())
    assert payload["type"] == "token"
    assert payload["delta"] == "hello"
    assert "ts" in payload


def test_context_compaction_reduces_tokens_and_keeps_recent():
    from langchain_core.messages import HumanMessage, ToolMessage
    from utils.context_budget import compact_messages, estimate_total_tokens

    msgs = [
        HumanMessage(content=f"Task {i} " + ("x" * 300))
        if i % 2 == 0
        else ToolMessage(content="ok " + ("y" * 400), tool_call_id=f"tc_{i}", name="run_command")
        for i in range(16)
    ]
    compacted, did_compact = compact_messages(
        msgs,
        context_limit=800,
        compact_ratio=0.5,
        keep_recent=4,
    )
    assert did_compact is True
    assert len(compacted) == 5
    assert estimate_total_tokens(compacted) < estimate_total_tokens(msgs)


def test_sandbox_workspace_tools_and_boundary_guard():
    tmp = tempfile.mkdtemp()
    os.environ["SANDBOX_BASE_DIR"] = tmp
    try:
        from sandbox.manager import SandboxManager
        from tools.workspace import edit_file, list_files, read_file, run_command, search_code, write_file
        import sandbox.manager as mgr_mod

        mgr_mod.sandbox_manager = SandboxManager(base_dir=Path(tmp))
        # Refresh reference inside workspace module
        import tools.workspace as ws_mod
        ws_mod.sandbox_manager = mgr_mod.sandbox_manager

        ws = "pytest_ws"
        assert json.loads(write_file.invoke({"workspace_id": ws, "path": "a.py", "content": "print(1)\n"}))["ok"] is True
        assert json.loads(edit_file.invoke({"workspace_id": ws, "path": "a.py", "target": "1", "replacement": "7"}))["ok"] is True
        assert "print(7)" in json.loads(read_file.invoke({"workspace_id": ws, "path": "a.py"}))["content"]
        assert "a.py" in json.loads(list_files.invoke({"workspace_id": ws}))["files"]
        assert len(json.loads(search_code.invoke({"workspace_id": ws, "pattern": "7"}))["matches"]) == 1

        escape = json.loads(read_file.invoke({"workspace_id": ws, "path": "../../etc/passwd"}))
        assert escape["ok"] is False
        assert "boundary" in escape["error"].lower()

        run = json.loads(run_command.invoke({"workspace_id": ws, "command": "python a.py"}))
        assert run["ok"] is True
        assert run["stdout"].strip() == "7"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_mcp_config_parser_handles_valid_and_invalid_json():
    from mcp.client import parse_mcp_servers_from_env

    assert parse_mcp_servers_from_env("") == []
    assert parse_mcp_servers_from_env("{bad-json") == []
    cfgs = parse_mcp_servers_from_env(
        json.dumps([{"name": "fs", "command": "npx", "args": ["-y", "server"]}])
    )
    assert len(cfgs) == 1
    assert cfgs[0].name == "fs"
    assert cfgs[0].command == "npx"


def test_tool_risk_levels_cover_workspace_tools():
    from tools import get_tool_risk

    assert get_tool_risk("read_file") == "safe"
    assert get_tool_risk("search_code") == "safe"
    assert get_tool_risk("delegate_task") == "safe"
    assert get_tool_risk("write_file") == "mutating"
    assert get_tool_risk("edit_file") == "mutating"
    assert get_tool_risk("run_command") == "destructive"
