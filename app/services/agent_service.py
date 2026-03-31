"""Background agent that organizes project data into structured memory."""

import json
import asyncio
import anthropic
from app.config import ANTHROPIC_API_KEY
from app import database as db

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

AGENT_SYSTEM_PROMPT = """You are a project knowledge organizer. Your job is to take all project data
(brief, conversations, images, existing memory) and create well-structured memory entries.

You will receive a JSON dump of all project data. Analyze it and create organized memory entries
using the save_memory tool. Organize information into these categories:

- "brief": Key facts from the project brief (goals, constraints, audience)
- "decisions": Important decisions made during conversations
- "research": Facts, data, or insights gathered
- "general": Anything else important

Create clear, concise memory entries with descriptive keys. Consolidate scattered information
into coherent entries. Remove redundancy but preserve all important details.

IMPORTANT: Use the save_memory tool to store each piece of organized knowledge."""

AGENT_TOOLS = [
    {
        "name": "save_memory",
        "description": "Save an organized piece of project knowledge to memory.",
        "input_schema": {
            "type": "object",
            "properties": {
                "key": {
                    "type": "string",
                    "description": "Descriptive key for this memory entry"
                },
                "value": {
                    "type": "string",
                    "description": "The organized information"
                },
                "category": {
                    "type": "string",
                    "enum": ["brief", "decisions", "research", "general"]
                }
            },
            "required": ["key", "value", "category"]
        }
    }
]


def _gather_project_data(project_id: str) -> dict:
    """Gather all project data into a single dict."""
    project = db.get_project(project_id)
    brief = db.get_brief(project_id)
    conversations = db.list_conversations(project_id)
    images = db.list_images(project_id)
    memory = db.list_memory(project_id)

    # Get messages for each conversation
    conv_data = []
    for conv in conversations:
        messages = db.get_messages(conv["id"])
        conv_data.append({
            "title": conv["title"],
            "messages": [{"role": m["role"], "content": m["content"]} for m in messages]
        })

    return {
        "project": project,
        "brief": brief,
        "conversations": conv_data,
        "images": [{"prompt": img["prompt"], "analysis": img.get("analysis")} for img in images],
        "existing_memory": memory,
    }


def run_organizer_agent(project_id: str, job_id: str):
    """Run the background agent to organize project knowledge."""
    try:
        db.update_agent_job(job_id, "running")

        # Gather all project data
        project_data = _gather_project_data(project_id)
        data_dump = json.dumps(project_data, indent=2, default=str)

        messages = [{
            "role": "user",
            "content": f"Here is all the data for this project. Analyze it and organize the knowledge into structured memory entries.\n\n{data_dump}"
        }]

        # Tool use loop
        max_iterations = 20
        memory_entries_saved = 0

        for _ in range(max_iterations):
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                system=AGENT_SYSTEM_PROMPT,
                tools=AGENT_TOOLS,
                messages=messages,
            )

            if response.stop_reason == "tool_use":
                assistant_content = []
                for block in response.content:
                    if block.type == "text":
                        assistant_content.append({"type": "text", "text": block.text})
                    elif block.type == "tool_use":
                        assistant_content.append({
                            "type": "tool_use",
                            "id": block.id,
                            "name": block.name,
                            "input": block.input,
                        })

                messages.append({"role": "assistant", "content": assistant_content})

                tool_results = []
                for block in response.content:
                    if block.type == "tool_use" and block.name == "save_memory":
                        db.upsert_memory(
                            project_id,
                            block.input["key"],
                            block.input["value"],
                            block.input.get("category", "general"),
                        )
                        memory_entries_saved += 1
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps({"saved": True, "key": block.input["key"]}),
                        })

                messages.append({"role": "user", "content": tool_results})
            else:
                # Agent is done
                summary = ""
                for block in response.content:
                    if block.type == "text":
                        summary += block.text

                db.update_agent_job(
                    job_id, "completed",
                    result=f"Organized {memory_entries_saved} memory entries. {summary}"
                )
                return

        db.update_agent_job(
            job_id, "completed",
            result=f"Completed after max iterations. Saved {memory_entries_saved} memory entries."
        )

    except Exception as e:
        db.update_agent_job(job_id, "failed", result=str(e))


async def run_organizer_agent_async(project_id: str, job_id: str):
    """Async wrapper to run the agent in a background thread."""
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, run_organizer_agent, project_id, job_id)
