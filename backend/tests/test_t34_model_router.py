import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from config.model_router import estimate_cost_usd, route_model


def test_model_router_selects_by_role_and_downgrades_on_low_budget():
    assert route_model("architect", budget_remaining_usd=1.0)["model"] == "gpt-4o"
    assert route_model("coding", budget_remaining_usd=1.0)["model"] == "gpt-4o-mini"
    assert route_model("architect", budget_remaining_usd=0.01)["tier"] == "budget_downgrade"
    assert estimate_cost_usd("gpt-4o-mini", 1_000_000, 1_000_000) == 0.75
