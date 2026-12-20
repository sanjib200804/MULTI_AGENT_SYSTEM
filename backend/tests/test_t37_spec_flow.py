import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from workflows.spec_graph import SPEC_STAGES, SpecState, advance_spec_stage


def test_spec_state_machine_steps_through_all_gates():
    st = SpecState(req_ids=["REQ-1"])
    assert st.stage == "idea"
    assert advance_spec_stage(st, approved=False).stage == "idea"

    for _ in SPEC_STAGES:
        advance_spec_stage(st, approved=True)

    assert st.completed is True
    assert st.approved_stages == SPEC_STAGES
