from supabase import create_client, Client
from app.config import SUPABASE_URL, SUPABASE_KEY

_client: Client | None = None


def get_supabase() -> Client:
    global _client
    if _client is None:
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


# ── Projects ────────────────────────────────────────────────

def create_project(name: str, description: str | None = None) -> dict:
    data = {"name": name}
    if description:
        data["description"] = description
    return get_supabase().table("projects").insert(data).execute().data[0]


def get_project(project_id: str) -> dict:
    return get_supabase().table("projects").select("*").eq("id", project_id).single().execute().data


def list_projects() -> list[dict]:
    return get_supabase().table("projects").select("*").order("created_at", desc=True).execute().data


def update_project(project_id: str, updates: dict) -> dict:
    clean = {k: v for k, v in updates.items() if v is not None}
    return get_supabase().table("projects").update(clean).eq("id", project_id).execute().data[0]


def delete_project(project_id: str):
    get_supabase().table("projects").delete().eq("id", project_id).execute()


# ── Briefs ──────────────────────────────────────────────────

def create_brief(project_id: str, data: dict) -> dict:
    data["project_id"] = project_id
    return get_supabase().table("briefs").insert(data).execute().data[0]


def get_brief(project_id: str) -> dict | None:
    result = get_supabase().table("briefs").select("*").eq("project_id", project_id).execute().data
    return result[0] if result else None


def update_brief(project_id: str, updates: dict) -> dict:
    clean = {k: v for k, v in updates.items() if v is not None}
    return get_supabase().table("briefs").update(clean).eq("project_id", project_id).execute().data[0]


# ── Conversations ───────────────────────────────────────────

def create_conversation(project_id: str, title: str = "New Conversation") -> dict:
    return get_supabase().table("conversations").insert({
        "project_id": project_id, "title": title
    }).execute().data[0]


def get_conversation(conversation_id: str) -> dict:
    return get_supabase().table("conversations").select("*").eq("id", conversation_id).single().execute().data


def list_conversations(project_id: str) -> list[dict]:
    return get_supabase().table("conversations").select("*").eq("project_id", project_id).order("created_at", desc=True).execute().data


# ── Messages ────────────────────────────────────────────────

def create_message(conversation_id: str, role: str, content: str, tool_calls: list | None = None) -> dict:
    data = {"conversation_id": conversation_id, "role": role, "content": content}
    if tool_calls:
        data["tool_calls"] = tool_calls
    return get_supabase().table("messages").insert(data).execute().data[0]


def get_messages(conversation_id: str, limit: int = 50) -> list[dict]:
    return get_supabase().table("messages").select("*").eq("conversation_id", conversation_id).order("created_at").limit(limit).execute().data


# ── Images ──────────────────────────────────────────────────

def create_image(project_id: str, prompt: str, image_url: str) -> dict:
    return get_supabase().table("images").insert({
        "project_id": project_id, "prompt": prompt, "image_url": image_url
    }).execute().data[0]


def get_image(image_id: str) -> dict:
    return get_supabase().table("images").select("*").eq("id", image_id).single().execute().data


def list_images(project_id: str) -> list[dict]:
    return get_supabase().table("images").select("*").eq("project_id", project_id).order("created_at", desc=True).execute().data


def update_image_analysis(image_id: str, analysis: str) -> dict:
    return get_supabase().table("images").update({"analysis": analysis}).eq("id", image_id).execute().data[0]


# ── Memory ──────────────────────────────────────────────────

def upsert_memory(project_id: str, key: str, value: str, category: str = "general") -> dict:
    return get_supabase().table("memory").upsert({
        "project_id": project_id, "key": key, "value": value, "category": category
    }, on_conflict="project_id,key").execute().data[0]


def get_memory(project_id: str, key: str) -> dict | None:
    result = get_supabase().table("memory").select("*").eq("project_id", project_id).eq("key", key).execute().data
    return result[0] if result else None


def list_memory(project_id: str, category: str | None = None) -> list[dict]:
    query = get_supabase().table("memory").select("*").eq("project_id", project_id)
    if category:
        query = query.eq("category", category)
    return query.order("category").order("key").execute().data


def delete_memory(project_id: str, key: str):
    get_supabase().table("memory").delete().eq("project_id", project_id).eq("key", key).execute()


# ── Agent Jobs ──────────────────────────────────────────────

def create_agent_job(project_id: str) -> dict:
    return get_supabase().table("agent_jobs").insert({
        "project_id": project_id, "status": "pending"
    }).execute().data[0]


def get_agent_job(job_id: str) -> dict:
    return get_supabase().table("agent_jobs").select("*").eq("id", job_id).single().execute().data


def update_agent_job(job_id: str, status: str, result: str | None = None) -> dict:
    data = {"status": status}
    if result is not None:
        data["result"] = result
    return get_supabase().table("agent_jobs").update(data).eq("id", job_id).execute().data[0]


def list_agent_jobs(project_id: str) -> list[dict]:
    return get_supabase().table("agent_jobs").select("*").eq("project_id", project_id).order("created_at", desc=True).execute().data
