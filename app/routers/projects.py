from fastapi import APIRouter, HTTPException
from app.models.schemas import (
    ProjectCreate, ProjectUpdate, ProjectResponse,
    BriefCreate, BriefUpdate, BriefResponse,
)
from app import database as db

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectResponse)
def create_project(body: ProjectCreate):
    return db.create_project(body.name, body.description)


@router.get("", response_model=list[ProjectResponse])
def list_projects():
    return db.list_projects()


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: str):
    try:
        return db.get_project(project_id)
    except Exception:
        raise HTTPException(404, "Project not found")


@router.patch("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: str, body: ProjectUpdate):
    updates = body.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(400, "No fields to update")
    return db.update_project(project_id, updates)


@router.delete("/{project_id}")
def delete_project(project_id: str):
    db.delete_project(project_id)
    return {"ok": True}


# ── Briefs ──────────────────────────────────────────────────

@router.post("/{project_id}/brief", response_model=BriefResponse)
def create_brief(project_id: str, body: BriefCreate):
    db.get_project(project_id)  # ensure project exists
    existing = db.get_brief(project_id)
    if existing:
        raise HTTPException(409, "Brief already exists for this project. Use PATCH to update.")
    data = body.model_dump(exclude_none=True)
    return db.create_brief(project_id, data)


@router.get("/{project_id}/brief", response_model=BriefResponse)
def get_brief(project_id: str):
    brief = db.get_brief(project_id)
    if not brief:
        raise HTTPException(404, "No brief found for this project")
    return brief


@router.patch("/{project_id}/brief", response_model=BriefResponse)
def update_brief(project_id: str, body: BriefUpdate):
    updates = body.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(400, "No fields to update")
    return db.update_brief(project_id, updates)
