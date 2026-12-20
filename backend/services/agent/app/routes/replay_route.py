import uuid
from fastapi import APIRouter, Header
from pydantic import BaseModel

from workflows.react_graph import react_graph

router = APIRouter(prefix="/agent/threads", tags=["Replay"])


class ForkCheckpointRequest(BaseModel):
    checkpoint_id: str | None = None
    new_thread_id: str | None = None


@router.get("/{thread_id}/checkpoints")
async def list_thread_checkpoints(
    thread_id: str,
    user_id: str = Header(..., alias="x-user-id"),
):
    config = {"configurable": {"thread_id": thread_id}}
    items = []
    for snap in react_graph.get_state_history(config):
        items.append({
            "checkpoint_id": snap.config.get("configurable", {}).get("checkpoint_id"),
            "next": list(snap.next or []),
            "iteration": snap.values.get("iteration", 0) if isinstance(snap.values, dict) else 0,
        })
        if len(items) >= 30:
            break
    return {"thread_id": thread_id, "checkpoints": items}


@router.post("/{thread_id}/fork")
async def fork_thread_from_checkpoint(
    thread_id: str,
    payload: ForkCheckpointRequest,
    user_id: str = Header(..., alias="x-user-id"),
):
    new_tid = payload.new_thread_id or f"fork_{uuid.uuid4().hex[:10]}"
    src_cfg = {"configurable": {"thread_id": thread_id}}
    if payload.checkpoint_id:
        src_cfg["configurable"]["checkpoint_id"] = payload.checkpoint_id

    snap = react_graph.get_state(src_cfg)
    values = dict(snap.values) if isinstance(snap.values, dict) else {}
    react_graph.update_state({"configurable": {"thread_id": new_tid}}, values)
    return {"ok": True, "parent_thread_id": thread_id, "forked_thread_id": new_tid}
