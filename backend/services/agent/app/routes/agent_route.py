from typing import Literal
from fastapi import APIRouter, UploadFile, File, Form, Header, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.agent_service import agent, stream_agent

router = APIRouter()

# In-memory approval decisions registry (mirrors LangGraph interrupt/resume state)
APPROVAL_DECISIONS: dict[tuple[str, str], str] = {}
SESSION_ALLOWLIST: dict[str, set[str]] = {}


class ApprovalRequest(BaseModel):
    call_id: str
    decision: Literal["approve", "reject", "always_allow_session"]
    tool_name: str | None = None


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