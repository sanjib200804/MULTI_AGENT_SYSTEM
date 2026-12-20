from typing import Literal
from fastapi import APIRouter, UploadFile, File, Form, Header, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.agent_service import agent, stream_agent

router = APIRouter()

# In-memory approval decisions & run control registries
APPROVAL_DECISIONS: dict[tuple[str, str], str] = {}
SESSION_ALLOWLIST: dict[str, set[str]] = {}
STOPPED_RUNS: set[str] = set()
STEER_QUEUES: dict[str, list[str]] = {}


class ApprovalRequest(BaseModel):
    call_id: str
    decision: Literal["approve", "reject", "always_allow_session"]
    tool_name: str | None = None


class SteerRequest(BaseModel):
    instruction: str


@router.post("/agent/runs/{run_id}/stop")
async def stop_run(
    run_id: str,
    user_id: str = Header(..., alias="x-user-id"),
):
    STOPPED_RUNS.add(run_id)
    return {"ok": True, "run_id": run_id, "status": "stopping", "user_id": user_id}


@router.post("/agent/runs/{run_id}/steer")
async def steer_run(
    run_id: str,
    payload: SteerRequest,
    user_id: str = Header(..., alias="x-user-id"),
):
    text = (payload.instruction or "").strip()
    if not text:
        return {"ok": False, "error": "instruction cannot be empty"}
    STEER_QUEUES.setdefault(run_id, []).append(text)
    return {"ok": True, "run_id": run_id, "queued": len(STEER_QUEUES[run_id]), "user_id": user_id}


class WorkspaceFileWriteRequest(BaseModel):
    path: str
    content: str


@router.get("/agent/workspaces/{workspace_id}/files")
async def list_workspace_files(
    workspace_id: str,
    user_id: str = Header(..., alias="x-user-id"),
):
    from tools.workspace import list_files
    import json as _json

    return _json.loads(list_files.invoke({"workspace_id": workspace_id}))


@router.get("/agent/workspaces/{workspace_id}/file")
async def read_workspace_file(
    workspace_id: str,
    path: str,
    user_id: str = Header(..., alias="x-user-id"),
):
    from tools.workspace import read_file
    import json as _json

    return _json.loads(read_file.invoke({"workspace_id": workspace_id, "path": path, "end_line": 400}))


@router.put("/agent/workspaces/{workspace_id}/file")
async def write_workspace_file(
    workspace_id: str,
    payload: WorkspaceFileWriteRequest,
    user_id: str = Header(..., alias="x-user-id"),
):
    from tools.workspace import write_file
    import json as _json

    return _json.loads(write_file.invoke({"workspace_id": workspace_id, "path": payload.path, "content": payload.content}))


@router.post("/agent/runs/{run_id}/approve")
async def approve_tool_call(
    run_id: str,
    payload: ApprovalRequest,
    user_id: str = Header(..., alias="x-user-id"),
):
    APPROVAL_DECISIONS[(run_id, payload.call_id)] = payload.decision
    if payload.decision == "always_allow_session" and payload.tool_name:
        SESSION_ALLOWLIST.setdefault(user_id, set()).add(payload.tool_name)
    return {
        "ok": True,
        "run_id": run_id,
        "call_id": payload.call_id,
        "decision": payload.decision,
    }


@router.post("/agent")
async def run_agent(
    prompt: str = Form(...),
    conversation_id: str = Form(...),
    agent_name: str = Form("auto"),
    user_id: str = Header(..., alias="x-user-id"),
    file: UploadFile | None = File(None)
):

    return await agent(
        user_id=user_id,
        prompt=prompt,
        conversation_id=conversation_id,
        selected_agent=agent_name,
        file=file
    )


@router.post("/agent/stream")
async def run_agent_stream(
    request: Request,
    prompt: str = Form(...),
    conversation_id: str = Form(...),
    agent_name: str = Form("auto"),
    user_id: str = Header(..., alias="x-user-id"),
    file: UploadFile | None = File(None),
):
    generator = stream_agent(
        user_id=user_id,
        prompt=prompt,
        conversation_id=conversation_id,
        selected_agent=agent_name,
        file=file,
        is_disconnected=request.is_disconnected,
    )
    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )