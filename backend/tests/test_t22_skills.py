import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from sandbox.manager import SandboxManager
from skills.loader import list_workspace_skills


def test_list_workspace_skills_loads_skills_and_custom_agents():
    tmp = tempfile.mkdtemp()
    try:
        mgr = SandboxManager(base_dir=Path(tmp))
        ws = "t22_ws"
        root = mgr.get_workspace_root(ws)
        (root / ".agentra" / "skills").mkdir(parents=True)
        (root / ".agentra" / "agents").mkdir(parents=True)

        (root / ".agentra" / "skills" / "deploy.md").write_text(
            "---\nname: deploy\ndescription: Deploy app\n---\nRun deploy steps.",
            encoding="utf-8",
        )
        (root / ".agentra" / "agents" / "sec.md").write_text(
            "---\nname: sec-reviewer\ndescription: Security audit\n---\nCheck OWASP.",
            encoding="utf-8",
        )

        items = list_workspace_skills(ws, sandbox_mgr=mgr)
        assert len(items) == 2
        assert items[0]["command"] == "/deploy"
        assert items[0]["kind"] == "skill"
        assert items[1]["command"] == "/sec-reviewer"
        assert items[1]["kind"] == "agent"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
