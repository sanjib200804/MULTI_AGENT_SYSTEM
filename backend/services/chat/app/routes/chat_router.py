from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.orm import Session

from app.database.database import get_db

from app.dependencies.get_current_user import (
    get_current_user_id
)

from app.services.conversation_service import (
    ConversationService
)

from app.services.message_service import (
    MessageService
)

from app.schemas.conversation_schema import (
    ConversationCreate,
    ConversationUpdate,
    ConversationResponse
)

from app.schemas.message_schema import (
    MessageCreate,
    MessageResponse
)

from app.models.message_model import MessageRole
from pydantic import BaseModel
from app.repositories.message_repository import MessageRepository


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


class SaveMessageRequest(BaseModel):
    conversationId: UUID
    role: MessageRole
    content: str
    images: list | None = None
    artifacts: list | None = None


@router.post(
    "/save-message",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED
)
async def save_message(
    data: SaveMessageRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    conv_service = ConversationService(db)
    try:
        conv_service.get_conversation(
            conversation_id=data.conversationId,
            user_id=user_id,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )

    message_repo = MessageRepository(db)
    try:
        message = message_repo.create(
            conversation_id=data.conversationId,
            role=data.role,
            content=data.content,
            images=data.images,
            artifacts=data.artifacts
        )
        return MessageResponse.model_validate(message)
    except Exception as e:
        print(f"Save Message DB Error: {e}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )



@router.post(
    "/conversations",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_conversation(
    data: ConversationCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    service = ConversationService(db)

    try:

        return service.create_conversation(
            user_id=user_id,
            title=data.title
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.get(
    "/conversations",
    response_model=list[ConversationResponse]
)
async def get_conversations(
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    service = ConversationService(db)

    return service.get_user_conversation(
        user_id=user_id
    )


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationResponse
)
async def get_conversation(
    conversation_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    service = ConversationService(db)

    try:

        return service.get_conversation(
            conversation_id=conversation_id,
            user_id=user_id
        )

    except ValueError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except PermissionError as e:

        raise HTTPException(
            status_code=403,
            detail=str(e)
        )


@router.patch(
    "/conversations/{conversation_id}",
    response_model=ConversationResponse
)
async def update_conversation(
    conversation_id: UUID,
    data: ConversationUpdate,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    service = ConversationService(db)

    try:

        return service.update_title(
            conversation_id=conversation_id,
            user_id=user_id,
            title=data.title
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except PermissionError as e:

        raise HTTPException(
            status_code=403,
            detail=str(e)
        )


@router.delete(
    "/conversations/{conversation_id}"
)
async def delete_conversation(
    conversation_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    service = ConversationService(db)

    try:

        service.delete_conversation(
            conversation_id=conversation_id,
            user_id=user_id
        )

        return {
            "message": "Conversation deleted successfully"
        }

    except ValueError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except PermissionError as e:

        raise HTTPException(
            status_code=403,
            detail=str(e)
        )


@router.post(
    "/conversations/{conversation_id}/messages",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_message(
    conversation_id: UUID,
    data: MessageCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    service = MessageService(db)

    try:

        return service.save_msg(
            conversation_id=conversation_id,
            user_id=user_id,
            role=MessageRole.USER,
            content=data.content
        )

    except ValueError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except PermissionError as e:

        raise HTTPException(
            status_code=403,
            detail=str(e)
        )


@router.get(
    "/conversations/{conversation_id}/messages",
    response_model=list[MessageResponse]
)
async def get_messages(
    conversation_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    service = MessageService(db)

    try:

        return service.get_messages(
            conversation_id=conversation_id,
            user_id=user_id
        )

    except ValueError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except PermissionError as e:

        raise HTTPException(
            status_code=403,
            detail=str(e)
        )


@router.get(
    "/messages/{message_id}",
    response_model=MessageResponse
)
async def get_message(
    message_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    service = MessageService(db)

    try:

        return service.get_message(
            message_id=message_id,
            user_id=user_id
        )

    except ValueError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except PermissionError as e:

        raise HTTPException(
            status_code=403,
            detail=str(e)
        )


@router.delete(
    "/messages/{message_id}"
)
async def delete_message(
    message_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    service = MessageService(db)

    try:

        service.delete_message(
            message_id=message_id,
            user_id=user_id
        )

        return {
            "message": "Message deleted successfully"
        }

    except ValueError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except PermissionError as e:

        raise HTTPException(
            status_code=403,
            detail=str(e)
        )


@router.get(
    "/get-messages/{conversation_id}",
    response_model=list[MessageResponse]
)
async def get_messages_by_conversation_id(
    conversation_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    conv_service = ConversationService(db)
    try:
        conv_service.get_conversation(
            conversation_id=conversation_id,
            user_id=user_id,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )

    service = MessageService(db)
    messages = service.message_repository.get_by_conversation_id(conversation_id)
    return [MessageResponse.model_validate(m) for m in messages]


class UpdateMessageRequest(BaseModel):
    content: str
    truncate_after: bool = True


@router.patch(
    "/messages/{message_id}",
    response_model=MessageResponse
)
async def update_message(
    message_id: UUID,
    data: UpdateMessageRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    from app.models.message_model import MessageModel

    service = MessageService(db)
    try:
        message = service.get_message(message_id=message_id, user_id=user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

    message.content = data.content
    if data.truncate_after:
        db.query(MessageModel).filter(
            MessageModel.conversation_id == message.conversation_id,
            MessageModel.created_at > message.created_at,
        ).delete(synchronize_session=False)

    db.commit()
    db.refresh(message)
    return MessageResponse.model_validate(message)


@router.get("/conversations/{conversation_id}/artifacts")
async def get_conversation_artifacts(
    conversation_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    from app.models.agent_run_model import ArtifactModel

    conv_service = ConversationService(db)
    try:
        conv_service.get_conversation(conversation_id=conversation_id, user_id=user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

    artifacts = (
        db.query(ArtifactModel)
        .filter(ArtifactModel.conversation_id == conversation_id)
        .order_by(ArtifactModel.created_at.desc(), ArtifactModel.version.desc())
        .all()
    )

    return [
        {
            "id": str(a.id),
            "conversation_id": str(a.conversation_id),
            "title": a.title,
            "kind": a.kind,
            "language": a.language,
            "version": a.version,
            "storage_key": a.storage_key,
            "content": a.content,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in artifacts
    ]


class AgentRunCreateRequest(BaseModel):
    run_id: str
    conversation_id: UUID
    model: str | None = None
    status: str = "running"


class AgentRunUpdateRequest(BaseModel):
    status: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0


class ToolCallCreateRequest(BaseModel):
    conversation_id: UUID
    name: str
    args_json: dict | None = None
    result_json: dict | None = None
    status: str = "ok"
    duration_ms: float | None = None


@router.post("/runs", status_code=status.HTTP_201_CREATED)
async def create_agent_run(
    data: AgentRunCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    from app.models.agent_run_model import AgentRunModel

    conv_service = ConversationService(db)
    try:
        conv_service.get_conversation(conversation_id=data.conversation_id, user_id=user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    run = AgentRunModel(
        run_id=data.run_id,
        conversation_id=data.conversation_id,
        model=data.model,
        status=data.status,
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return {"id": str(run.id), "run_id": run.run_id, "status": run.status}


@router.patch("/runs/{run_id}")
async def update_agent_run(
    run_id: str,
    data: AgentRunUpdateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    from datetime import datetime, timezone
    from app.models.agent_run_model import AgentRunModel

    run = db.query(AgentRunModel).filter(AgentRunModel.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")

    conv_service = ConversationService(db)
    try:
        conv_service.get_conversation(conversation_id=run.conversation_id, user_id=user_id)
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    run.status = data.status
    run.input_tokens = data.input_tokens
    run.output_tokens = data.output_tokens
    run.cost_usd = data.cost_usd
    if data.status in {"completed", "error", "cancelled"}:
        run.finished_at = datetime.now(timezone.utc)
    db.commit()
    return {"run_id": run.run_id, "status": run.status}


@router.post("/runs/{run_id}/tool-calls", status_code=status.HTTP_201_CREATED)
async def create_tool_call(
    run_id: str,
    data: ToolCallCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    from app.models.agent_run_model import ToolCallModel

    conv_service = ConversationService(db)
    try:
        conv_service.get_conversation(conversation_id=data.conversation_id, user_id=user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    tc = ToolCallModel(
        run_id=run_id,
        name=data.name,
        args_json=data.args_json or {},
        result_json=data.result_json or {},
        status=data.status,
        duration_ms=data.duration_ms,
    )
    db.add(tc)
    db.commit()
    db.refresh(tc)
    return {"id": str(tc.id), "run_id": tc.run_id, "name": tc.name, "status": tc.status}


@router.get("/conversations/{conversation_id}/runs")
async def list_conversation_runs(
    conversation_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    from app.models.agent_run_model import AgentRunModel

    conv_service = ConversationService(db)
    try:
        conv_service.get_conversation(conversation_id=conversation_id, user_id=user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    runs = (
        db.query(AgentRunModel)
        .filter(AgentRunModel.conversation_id == conversation_id)
        .order_by(AgentRunModel.started_at.desc())
        .all()
    )
    return [
        {
            "id": str(r.id),
            "run_id": r.run_id,
            "status": r.status,
            "model": r.model,
            "input_tokens": r.input_tokens,
            "output_tokens": r.output_tokens,
            "cost_usd": r.cost_usd,
            "started_at": r.started_at.isoformat() if r.started_at else None,
            "finished_at": r.finished_at.isoformat() if r.finished_at else None,
        }
        for r in runs
    ]


@router.post("/conversations/{conversation_id}/fork", status_code=status.HTTP_201_CREATED)
async def fork_conversation(
    conversation_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    from app.models.conversation_model import ConversationModel
    from app.models.message_model import MessageModel

    conv_service = ConversationService(db)
    try:
        orig = conv_service.get_conversation(conversation_id=conversation_id, user_id=user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    forked = ConversationModel(user_id=user_id, title=f"Fork: {orig.title or 'Chat'}")
    db.add(forked)
    db.flush()

    orig_msgs = db.query(MessageModel).filter(MessageModel.conversation_id == conversation_id).all()
    for m in orig_msgs:
        db.add(MessageModel(
            conversation_id=forked.id,
            role=m.role,
            content=m.content,
            images=m.images,
            artifacts=m.artifacts,
        ))
    db.commit()
    db.refresh(forked)
    return {"id": str(forked.id), "title": forked.title, "copied_messages": len(orig_msgs)}


@router.post("/conversations/{conversation_id}/share")
async def share_conversation(
    conversation_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    import hashlib

    conv_service = ConversationService(db)
    try:
        conv_service.get_conversation(conversation_id=conversation_id, user_id=user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    share_token = hashlib.sha256(f"{conversation_id}:{user_id}".encode()).hexdigest()[:16]
    return {"conversation_id": str(conversation_id), "share_token": share_token, "share_path": f"/share/{share_token}"}


@router.get("/runs/{run_id}/trace")
async def get_run_trace(
    run_id: str,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    from app.models.agent_run_model import AgentRunModel, ToolCallModel

    run = db.query(AgentRunModel).filter(AgentRunModel.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")

    conv_service = ConversationService(db)
    try:
        conv_service.get_conversation(conversation_id=run.conversation_id, user_id=user_id)
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    spans = (
        db.query(ToolCallModel)
        .filter(ToolCallModel.run_id == run_id)
        .order_by(ToolCallModel.created_at.asc())
        .all()
    )
    return {
        "run_id": run.run_id,
        "status": run.status,
        "model": run.model,
        "input_tokens": run.input_tokens,
        "output_tokens": run.output_tokens,
        "cost_usd": run.cost_usd,
        "spans": [
            {
                "id": str(s.id),
                "name": s.name,
                "status": s.status,
                "duration_ms": s.duration_ms,
                "args": s.args_json,
                "result": s.result_json,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
            for s in spans
        ],
    }


