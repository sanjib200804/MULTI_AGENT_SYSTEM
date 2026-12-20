from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.dependencies.get_current_user import get_current_user_id
from app.models.project_model import ProjectModel

router = APIRouter(prefix="/chat/projects", tags=["Projects"])


class ProjectCreateRequest(BaseModel):
    name: str
    instructions: str = ""


class ProjectUpdateRequest(BaseModel):
    name: str | None = None
    instructions: str | None = None


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_project(
    data: ProjectCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    project = ProjectModel(user_id=user_id, name=data.name.strip(), instructions=data.instructions)
    db.add(project)
    db.commit()
    db.refresh(project)
    return {
        "id": str(project.id),
        "user_id": str(project.user_id),
        "name": project.name,
        "instructions": project.instructions,
    }


@router.get("")
async def list_projects(
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(ProjectModel)
        .filter(ProjectModel.user_id == user_id)
        .order_by(ProjectModel.updated_at.desc())
        .all()
    )
    return [
        {
            "id": str(p.id),
            "name": p.name,
            "instructions": p.instructions,
        }
        for p in rows
    ]


@router.patch("/{project_id}")
async def update_project(
    project_id: UUID,
    data: ProjectUpdateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if project.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if data.name is not None:
        project.name = data.name.strip()
    if data.instructions is not None:
        project.instructions = data.instructions
    db.commit()
    db.refresh(project)
    return {"id": str(project.id), "name": project.name, "instructions": project.instructions}


@router.delete("/{project_id}")
async def delete_project(
    project_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if project.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    db.delete(project)
    db.commit()
    return {"ok": True}


class MemoryCreateRequest(BaseModel):
    kind: str = "lesson"
    content: str
    source_run_id: str | None = None


@router.post("/{project_id}/memories", status_code=status.HTTP_201_CREATED)
async def add_project_memory(
    project_id: UUID,
    data: MemoryCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    from app.models.memory_model import ProjectMemoryModel

    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if project.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    mem = ProjectMemoryModel(
        project_id=project_id,
        user_id=user_id,
        kind=data.kind,
        content=data.content.strip(),
        source_run_id=data.source_run_id,
    )
    db.add(mem)
    db.commit()
    db.refresh(mem)
    return {"id": str(mem.id), "kind": mem.kind, "content": mem.content}


@router.get("/{project_id}/memories")
async def list_project_memories(
    project_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    from app.models.memory_model import ProjectMemoryModel

    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if project.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    rows = (
        db.query(ProjectMemoryModel)
        .filter(ProjectMemoryModel.project_id == project_id)
        .order_by(ProjectMemoryModel.created_at.desc())
        .all()
    )
    return [{"id": str(m.id), "kind": m.kind, "content": m.content} for m in rows]


@router.delete("/{project_id}/memories/{memory_id}")
async def delete_project_memory(
    project_id: UUID,
    memory_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    from app.models.memory_model import ProjectMemoryModel

    mem = db.query(ProjectMemoryModel).filter(
        ProjectMemoryModel.id == memory_id,
        ProjectMemoryModel.project_id == project_id,
    ).first()
    if not mem:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Memory not found")
    if mem.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    db.delete(mem)
    db.commit()
    return {"ok": True}
