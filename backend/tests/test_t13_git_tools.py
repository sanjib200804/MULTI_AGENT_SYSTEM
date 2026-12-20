import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

import sandbox.manager as mgr_mod
import tools.git as git_mod
from sandbox.manager import SandboxManager
from tools import get_tool_risk
from tools.git import git_branch, git_commit, git_diff, git_status


def test_git_tools_risk_levels():
    assert get_tool_risk("git_status") == "safe"
    assert get_tool_risk("git_diff") == "safe"
    assert get_tool_risk("git_branch") == "mutating"
    assert get_tool_risk("git_commit") == "mutating"
    assert get_tool_risk("git_push") == "destructive"
    assert get_tool_risk("git_create_pr") == "destructive"


def test_git_workflow_in_temp_repo():
    tmp = tempfile.mkdtemp()
    try:
        mgr = SandboxManager(base_dir=Path(tmp))
        mgr_mod.sandbox_manager = mgr
        git_mod.sandbox_manager = mgr
        ws = "git_ws"
        root = mgr.get_workspace_root(ws)

        subprocess.run(["git", "init"], cwd=str(root), check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@agentra.dev"], cwd=str(root), check=True)
        subprocess.run(["git", "config", "user.name", "Agentra Test"], cwd=str(root), check=True)

        (root / "hello.txt").write_text("v1\n", encoding="utf-8")
        st = json.loads(git_status.invoke({"workspace_id": ws}))
        assert st["ok"] is True
        assert "hello.txt" in st["stdout"]

        cm = json.loads(git_commit.invoke({"workspace_id": ws, "message": "init"}))
        assert cm["ok"] is True

        br = json.loads(git_branch.invoke({"workspace_id": ws, "name": "feat/test"}))
        assert br["ok"] is True

        (root / "hello.txt").write_text("v2\n", encoding="utf-8")
        df = json.loads(git_diff.invoke({"workspace_id": ws}))
        assert df["ok"] is True
        assert "+v2" in df["stdout"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
