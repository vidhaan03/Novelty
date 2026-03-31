from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# --- Projects ---
class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class ProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    created_at: str
    updated_at: str


# --- Briefs ---
class BriefCreate(BaseModel):
    title: str
    description: Optional[str] = None
    goals: Optional[list[str]] = None
    target_audience: Optional[str] = None
    reference_links: Optional[list[str]] = None
    constraints: Optional[str] = None
    status: Optional[str] = "draft"

class BriefUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    goals: Optional[list[str]] = None
    target_audience: Optional[str] = None
    reference_links: Optional[list[str]] = None
    constraints: Optional[str] = None
    status: Optional[str] = None

class BriefResponse(BaseModel):
    id: str
    project_id: str
    title: str
    description: Optional[str] = None
    goals: Optional[list[str]] = None
    target_audience: Optional[str] = None
    reference_links: Optional[list[str]] = None
    constraints: Optional[str] = None
    status: str
    created_at: str
    updated_at: str


# --- Conversations ---
class ConversationCreate(BaseModel):
    title: Optional[str] = "New Conversation"

class ConversationResponse(BaseModel):
    id: str
    project_id: str
    title: str
    created_at: str


# --- Messages ---
class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    tool_calls: Optional[list] = None
    created_at: str


# --- Chat ---
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    tool_results: Optional[list] = None


# --- Images ---
class ImageGenerateRequest(BaseModel):
    prompt: str
    conversation_id: Optional[str] = None

class ImageAnalyzeRequest(BaseModel):
    image_id: str
    question: Optional[str] = "Describe this image in detail."

class ImageResponse(BaseModel):
    id: str
    project_id: str
    prompt: str
    image_url: str
    analysis: Optional[str] = None
    created_at: str


# --- Memory ---
class MemoryEntry(BaseModel):
    key: str
    value: str
    category: Optional[str] = "general"

class MemoryResponse(BaseModel):
    id: str
    project_id: str
    key: str
    value: str
    category: str
    created_at: str
    updated_at: str


# --- Agent Jobs ---
class AgentJobResponse(BaseModel):
    id: str
    project_id: str
    status: str
    result: Optional[str] = None
    created_at: str
    updated_at: str
