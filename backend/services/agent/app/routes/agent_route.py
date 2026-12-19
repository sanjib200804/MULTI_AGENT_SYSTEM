from fastapi import APIRouter, UploadFile, File, Form, Header, Request
from fastapi.responses import StreamingResponse

from app.services.agent_service import agent, stream_agent

router = APIRouter()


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