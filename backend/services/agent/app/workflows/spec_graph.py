from dataclasses import dataclass, field

SPEC_STAGES = ["idea", "prd", "architecture", "tasks", "code", "tests"]


@dataclass
class SpecState:
    stage: str = "idea"
    req_ids: list[str] = field(default_factory=list)
    approved_stages: list[str] = field(default_factory=list)
    completed: bool = False


def advance_spec_stage(state: SpecState, approved: bool = True) -> SpecState:
    """Advance spec-driven pipeline to the next gated stage when approved."""
    if not approved or state.completed:
        return state

    if state.stage not in state.approved_stages:
        state.approved_stages.append(state.stage)

    idx = SPEC_STAGES.index(state.stage)
    if idx + 1 >= len(SPEC_STAGES):
        state.completed = True
    else:
        state.stage = SPEC_STAGES[idx + 1]
    return state
