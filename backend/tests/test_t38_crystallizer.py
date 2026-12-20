import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from workflows.verifier import build_regression_test_prompt


def test_crystallizer_triggers_only_on_repaired_pass():
    assert build_regression_test_prompt("Fix bug", {"status": "passed"}, repair_attempts=0) is None
    assert build_regression_test_prompt("Fix bug", {"status": "failed"}, repair_attempts=1) is None
    prompt = build_regression_test_prompt("Fix bug", {"status": "passed"}, repair_attempts=2)
    assert prompt is not None
    assert "regression test" in prompt.lower()
