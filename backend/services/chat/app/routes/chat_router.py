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
    db: Session = Depends(get_db)
):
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
    db: Session = Depends(get_db)
):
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


