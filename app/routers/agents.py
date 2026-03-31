import asyncio
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.schemas import AgentJobResponse
from app import database as db
from app.services import agent_service

router = APIRouter(prefix="/projects/{project_id}/agent", tags=["agent"])


@router.post("/organize", response_model=AgentJobResponse)
async def trigger_organize_agent(project_id: str, background_tasks: BackgroundTasks):
    """Trigger the background agent to organize project knowledge into structured memory."""
    try:
        db.get_project(project_id)
    except Exception:
        raise HTTPException(404, "Project not found")

    job = db.create_agent_job(project_id)
    background_tasks.add_task(agent_service.run_organizer_agent, project_id, job["id"])
    return job


@router.get("/jobs", response_model=list[AgentJobResponse])
def list_jobs(project_id: str):
    """List all agent jobs for a project."""
    return db.list_agent_jobs(project_id)


@router.get("/jobs/{job_id}", response_model=AgentJobResponse)
def get_job(project_id: str, job_id: str):
    """Poll the status of a specific agent job."""
    try:
        return db.get_agent_job(job_id)
    except Exception:
        raise HTTPException(404, "Job not found")
