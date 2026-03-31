# AI Project Assistant

A FastAPI backend where users can chat with Claude about their projects, generate and analyze images, and organize project knowledge using AI agents.

## Tech Stack

- **Python + FastAPI** — API framework
- **Claude API** (Anthropic) — Chat with tool use, background agent
- **Gemini API** (Google) — Image analysis via vision model
- **Supabase** — PostgreSQL database
- **Pollinations.ai** — Free image generation (no API key needed)

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy env and fill in your keys
cp .env.example .env

# 3. Run the SQL migration against your Supabase database
#    (paste migrations/001_schema.sql into the Supabase SQL Editor)

# 4. Start the server
uvicorn app.main:app --reload
```

## Schema Design

```
projects
├── briefs          (1:1 — one brief per project)
├── conversations   (1:many)
│   └── messages    (1:many — ordered chat history)
├── images          (1:many — generated images linked to project)
├── memory          (1:many — key-value store, unique per project+key)
└── agent_jobs      (1:many — background agent execution log)
```

### Key decisions

| Decision | Rationale |
|---|---|
| **One brief per project** (unique constraint) | A project's identity is defined by a single brief. Multiple briefs would create ambiguity about scope/goals. Updates are done via PATCH. |
| **Memory as key-value with categories** | Simple to query and upsert. Categories (`brief`, `decisions`, `research`, `general`) let the agent and Claude organize knowledge without a rigid schema. The unique constraint on `(project_id, key)` enables idempotent upserts. |
| **Messages store tool_calls as JSONB** | Preserves the full tool use history for debugging and replay, without needing a separate tool_calls table. |
| **Agent jobs as a status machine** | `pending → running → completed/failed` with a result field. Simple to poll, no complex job queue needed for a single-agent system. |
| **Images linked to project (not conversation)** | Images are project-level assets that may be referenced across conversations. The generation prompt and analysis are stored alongside the URL. |

## API Endpoints

### Projects & Briefs

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/projects` | Create a project |
| `GET` | `/projects` | List all projects |
| `GET` | `/projects/{id}` | Get a project |
| `PATCH` | `/projects/{id}` | Update a project |
| `DELETE` | `/projects/{id}` | Delete a project (cascades) |
| `POST` | `/projects/{id}/brief` | Create the project brief |
| `GET` | `/projects/{id}/brief` | Get the project brief |
| `PATCH` | `/projects/{id}/brief` | Update the project brief |

### Chat

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/projects/{id}/chat` | Send a message (creates conversation if needed) |
| `GET` | `/projects/{id}/chat/conversations` | List conversations |
| `GET` | `/projects/{id}/chat/conversations/{conv_id}/messages` | Get message history |

**Chat request body:**
```json
{
  "message": "What should our tech stack be?",
  "conversation_id": "optional-uuid"
}
```

Claude has access to these tools during chat:
- `save_memory` / `recall_memory` — persist/retrieve project knowledge
- `generate_image` — create images from prompts
- `analyze_image` — analyze images with Gemini vision
- `list_project_images` — list project images
- `get_project_brief` — read the project brief

### Images

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/projects/{id}/images/generate` | Generate an image from a prompt |
| `POST` | `/projects/{id}/images/analyze` | Analyze an image with Gemini |
| `GET` | `/projects/{id}/images` | List project images |
| `GET` | `/projects/{id}/images/{image_id}` | Get a specific image |

### Memory

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/projects/{id}/memory` | Save a memory entry (upserts by key) |
| `GET` | `/projects/{id}/memory` | List memory (optional `?category=` filter) |
| `GET` | `/projects/{id}/memory/{key}` | Get a specific memory entry |
| `DELETE` | `/projects/{id}/memory/{key}` | Delete a memory entry |

### Background Agent

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/projects/{id}/agent/organize` | Trigger the organizer agent |
| `GET` | `/projects/{id}/agent/jobs` | List all agent jobs |
| `GET` | `/projects/{id}/agent/jobs/{job_id}` | Poll job status |

## Agent System

The **organizer agent** is a background sub-agent that:

1. **Gathers** all project data (brief, conversations, images, existing memory)
2. **Analyzes** the data using Claude with a specialized system prompt
3. **Organizes** knowledge into structured memory entries via tool use
4. **Tracks status** through the `agent_jobs` table (`pending → running → completed/failed`)

### How it works

```
POST /projects/{id}/agent/organize
  → Creates a job record (status: "pending")
  → Returns the job immediately
  → Runs the agent in a FastAPI BackgroundTask

The agent:
  1. Reads all project data from the database
  2. Sends it to Claude with instructions to organize
  3. Claude calls save_memory repeatedly to create structured entries
  4. When done, updates the job to "completed" with a summary

Poll status:
GET /projects/{id}/agent/jobs/{job_id}
  → Returns { status: "running" | "completed" | "failed", result: "..." }
```

The agent uses a tool-use loop (up to 20 iterations) so Claude can save multiple memory entries. Each entry is categorized (`brief`, `decisions`, `research`, `general`) for easy retrieval.

## Memory System

Memory is scoped per project and works at two levels:

1. **Chat-level**: Claude automatically checks memory (`recall_memory`) before responding and saves important information (`save_memory`) during conversation.
2. **Agent-level**: The organizer agent reads all project data and creates/updates structured memory entries.

Memory entries are key-value pairs with categories. The unique constraint on `(project_id, key)` means saving with an existing key updates the value (upsert), preventing duplicates.
