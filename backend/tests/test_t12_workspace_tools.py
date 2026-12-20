import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

import sandbox.manager as mgr_mod
import tools.workspace as ws_mod
from sandbox.manager import SandboxManager
from tools.workspace import edit_file, search_code, write_file


def test_edit_file_returns_unified_diff_and_guards_ambiguous_match():
    tmp = tempfile.mkdtemp()
    try:
        mgr = SandboxManager(base_dir=Path(tmp))
        mgr_mod.sandbox_manager = mgr
        ws_mod.sandbox_manager = mgr
        ws = "t12_ws"

        write_file.invoke({"workspace_id": ws, "path": "app.py", "content": "x = 1\nx = 1\n"})
        ambig = json.loads(edit_file.invoke({"workspace_id": ws, "path": "app.py", "target": "x = 1", "replacement": "x = 2"}))
        assert ambig["ok"] is False
        assert "matched 2 times" in ambig["error"]

        ok_all = json.loads(
            edit_file.invoke({
                "workspace_id": ws,
                "path": "app.py",
                "target": "x = 1",
                "replacement": "x = 2",
                "replace_all": True,
            })
        )
        assert ok_all["ok"] is True
        assert ok_all["replacements"] == 2
        assert "-x = 1" in ok_all["diff"]
        assert "+x = 2" in ok_all["diff"]

        found = json.loads(search_code.invoke({"workspace_id": ws, "pattern": "x = 2"}))
        assert found["ok"] is True
        assert len(found["matches"]) == 2
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
