from fastapi import APIRouter, HTTPException
from app.models.schemas import (
    ChatRequest, ChatResponse,
    ConversationCreate, ConversationResponse, MessageResponse,
)
from app import database as db
from app.services import chat_service

router = APIRouter(prefix="/projects/{project_id}/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def send_message(project_id: str, body: ChatRequest):
    try:
        db.get_project(project_id)
    except Exception:
        raise HTTPException(404, "Project not found")
    return chat_service.chat(project_id, body.message, body.conversation_id)


@router.get("/conversations", response_model=list[ConversationResponse])
def list_conversations(project_id: str):
    return db.list_conversations(project_id)


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageResponse])
def get_messages(project_id: str, conversation_id: str):
    return db.get_messages(conversation_id)
