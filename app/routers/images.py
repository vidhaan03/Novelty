from fastapi import APIRouter, HTTPException
from app.models.schemas import ImageGenerateRequest, ImageAnalyzeRequest, ImageResponse
from app import database as db
from app.services import image_service

router = APIRouter(prefix="/projects/{project_id}/images", tags=["images"])


@router.post("/generate", response_model=ImageResponse)
def generate_image(project_id: str, body: ImageGenerateRequest):
    try:
        db.get_project(project_id)
    except Exception:
        raise HTTPException(404, "Project not found")
    return image_service.generate_image(project_id, body.prompt)


@router.post("/analyze")
def analyze_image(project_id: str, body: ImageAnalyzeRequest):
    try:
        analysis = image_service.analyze_image(body.image_id, body.question)
        return {"analysis": analysis, "image_id": body.image_id}
    except Exception as e:
        raise HTTPException(400, str(e))


@router.get("", response_model=list[ImageResponse])
def list_images(project_id: str):
    return db.list_images(project_id)


@router.get("/{image_id}", response_model=ImageResponse)
def get_image(project_id: str, image_id: str):
    try:
        return db.get_image(image_id)
    except Exception:
        raise HTTPException(404, "Image not found")
