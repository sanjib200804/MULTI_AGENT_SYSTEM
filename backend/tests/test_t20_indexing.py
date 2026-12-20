import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

import indexing.indexer as idx_mod
import sandbox.manager as mgr_mod
from sandbox.manager import SandboxManager
from tools import get_tool_risk
from tools.semantic_search import semantic_code_search


def test_semantic_code_search_indexes_and_finds_symbols():
    tmp = tempfile.mkdtemp()
    try:
        mgr = SandboxManager(base_dir=Path(tmp))
        mgr_mod.sandbox_manager = mgr
        idx_mod.sandbox_manager = mgr
        ws = "t20_ws"
        root = mgr.get_workspace_root(ws)

        (root / "auth.py").write_text("def verify_jwt_token(tok):\n    return True\n", encoding="utf-8")
        (root / "ui.jsx").write_text("export function ChatSidebar() {\n  return null;\n}\n", encoding="utf-8")

        assert get_tool_risk("semantic_code_search") == "safe"
        res = json.loads(semantic_code_search.invoke({"workspace_id": ws, "query": "verify jwt token"}))
        assert res["ok"] is True
        assert len(res["matches"]) >= 1
        assert res["matches"][0]["symbol"] == "verify_jwt_token"
        assert res["matches"][0]["path"] == "auth.py"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
