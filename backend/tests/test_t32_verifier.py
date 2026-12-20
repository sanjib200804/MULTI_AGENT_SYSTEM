import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from sandbox.manager import SandboxManager
from workflows.verifier import detect_project_checks, format_verification_failure, run_verification


def test_detect_project_checks_finds_python_and_node(tmp_path):
    (tmp_path / "test_app.py").write_text("def test_ok(): assert True\n", encoding="utf-8")
    (tmp_path / "package.json").write_text('{"scripts": {"lint": "eslint .", "build": "vite build"}}', encoding="utf-8")

    checks = detect_project_checks(tmp_path)
    names = [c["check"] for c in checks]
    assert "pytest" in names
    assert "npm_lint" in names
    assert "npm_build" in names


def test_verifier_self_heal_flow_detects_failure_then_passes():
    tmp = tempfile.mkdtemp()
    try:
        mgr = SandboxManager(base_dir=Path(tmp))
        ws = "verify_ws"
        root = mgr.get_workspace_root(ws)
        (root / "test_math.py").write_text("def test_add():\n    assert 1 + 1 == 3\n", encoding="utf-8")

        r1 = run_verification(ws, sandbox_mgr=mgr)
        assert r1["status"] == "failed"
        msg = format_verification_failure(r1)
        assert "pytest" in msg

        # Repair the broken test
        (root / "test_math.py").write_text("def test_add():\n    assert 1 + 1 == 2\n", encoding="utf-8")
        r2 = run_verification(ws, sandbox_mgr=mgr)
        assert r2["status"] == "passed"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
