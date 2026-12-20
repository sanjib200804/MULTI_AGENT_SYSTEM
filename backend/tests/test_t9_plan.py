import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from schemas.events import format_sse
from tools import get_tool_risk
from tools.plan import update_plan


def test_update_plan_normalizes_steps_and_statuses():
    raw = json.dumps([
        {"title": "Inspect repo", "status": "done"},
        {"title": "Write tests", "status": "in_progress"},
        {"title": "Unknown status step", "status": "weird"},
        {"title": "   ", "status": "pending"},
    ])
    res = json.loads(update_plan.invoke({"steps_json": raw}))
    assert res["ok"] is True
    assert len(res["plan"]) == 3
    assert res["plan"][0] == {"title": "Inspect repo", "status": "done"}
    assert res["plan"][1] == {"title": "Write tests", "status": "in_progress"}
    assert res["plan"][2] == {"title": "Unknown status step", "status": "pending"}


def test_update_plan_rejects_non_array():
    res = json.loads(update_plan.invoke({"steps_json": '{"title": "bad"}'}))
    assert res["ok"] is False


def test_update_plan_risk_is_safe_and_sse_formats():
    assert get_tool_risk("update_plan") == "safe"
    frame = format_sse("plan.update", steps=[{"title": "Step 1", "status": "done"}])
    assert frame.startswith("data: ")
    payload = json.loads(frame[6:].strip())
    assert payload["type"] == "plan.update"
    assert payload["steps"][0]["status"] == "done"
