from fastapi import APIRouter, HTTPException
from app.models.schemas import MemoryEntry, MemoryResponse
from app import database as db

router = APIRouter(prefix="/projects/{project_id}/memory", tags=["memory"])


@router.post("", response_model=MemoryResponse)
def save_memory(project_id: str, body: MemoryEntry):
    return db.upsert_memory(project_id, body.key, body.value, body.category)


@router.get("", response_model=list[MemoryResponse])
def list_memory(project_id: str, category: str | None = None):
    return db.list_memory(project_id, category)


@router.get("/{key}", response_model=MemoryResponse)
def get_memory(project_id: str, key: str):
    entry = db.get_memory(project_id, key)
    if not entry:
        raise HTTPException(404, f"No memory entry with key '{key}'")
    return entry


@router.delete("/{key}")
def delete_memory(project_id: str, key: str):
    db.delete_memory(project_id, key)
    return {"ok": True}
