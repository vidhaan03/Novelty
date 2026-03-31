"""Chat service — orchestrates Claude API calls with tool use."""

import json
import anthropic
from app.config import ANTHROPIC_API_KEY
from app.tools.definitions import TOOLS
from app import database as db
from app.services import image_service

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """You are an AI project assistant. You help users plan, organize, and execute their projects.

Before responding to any question, ALWAYS use the recall_memory tool to check what you already know about this project.

You have access to the following tools:
- save_memory / recall_memory: Persist and retrieve project knowledge
- generate_image: Create images from text prompts
- analyze_image: Analyze generated images using AI vision
- list_project_images: See all images in this project
- get_project_brief: View the project's brief

Be proactive about saving important information to memory. When a user shares goals, decisions, preferences, or key facts, save them immediately.
"""


def _execute_tool(tool_name: str, tool_input: dict, project_id: str) -> str:
    """Execute a tool call and return the result as a string."""
    if tool_name == "save_memory":
        entry = db.upsert_memory(
            project_id,
            tool_input["key"],
            tool_input["value"],
            tool_input.get("category", "general"),
        )
        return json.dumps({"saved": True, "key": entry["key"]})

    elif tool_name == "recall_memory":
        key = tool_input.get("key")
        category = tool_input.get("category")
        if key:
            entry = db.get_memory(project_id, key)
            return json.dumps(entry if entry else {"error": f"No memory found for key '{key}'"})
        else:
            entries = db.list_memory(project_id, category)
            return json.dumps(entries)

    elif tool_name == "generate_image":
        image = image_service.generate_image(project_id, tool_input["prompt"])
        return json.dumps({
            "image_id": image["id"],
            "image_url": image["image_url"],
            "prompt": image["prompt"],
        })

    elif tool_name == "analyze_image":
        analysis = image_service.analyze_image(
            tool_input["image_id"],
            tool_input.get("question", "Describe this image in detail."),
        )
        return json.dumps({"analysis": analysis})

    elif tool_name == "list_project_images":
        images = db.list_images(project_id)
        return json.dumps([{
            "id": img["id"], "prompt": img["prompt"],
            "image_url": img["image_url"], "analysis": img.get("analysis"),
        } for img in images])

    elif tool_name == "get_project_brief":
        brief = db.get_brief(project_id)
        return json.dumps(brief if brief else {"error": "No brief found for this project"})

    return json.dumps({"error": f"Unknown tool: {tool_name}"})


def chat(project_id: str, message: str, conversation_id: str | None = None) -> dict:
    """Send a message and get a response, handling tool use loops."""

    # Create or retrieve conversation
    if not conversation_id:
        conv = db.create_conversation(project_id)
        conversation_id = conv["id"]

    # Save user message
    db.create_message(conversation_id, "user", message)

    # Build message history from DB
    db_messages = db.get_messages(conversation_id)
    api_messages = []
    for msg in db_messages:
        if msg["role"] in ("user", "assistant"):
            api_messages.append({"role": msg["role"], "content": msg["content"]})

    # Call Claude with tool use loop
    tool_results_log = []
    max_iterations = 10

    for _ in range(max_iterations):
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=api_messages,
        )

        # Check if Claude wants to use tools
        if response.stop_reason == "tool_use":
            # Build assistant message with all content blocks
            assistant_content = []
            for block in response.content:
                if block.type == "text":
                    assistant_content.append({
                        "type": "text",
                        "text": block.text,
                    })
                elif block.type == "tool_use":
                    assistant_content.append({
                        "type": "tool_use",
                        "id": block.id,
                        "name": block.name,
                        "input": block.input,
                    })

            api_messages.append({"role": "assistant", "content": assistant_content})

            # Execute each tool and build tool results
            tool_result_blocks = []
            for block in response.content:
                if block.type == "tool_use":
                    result = _execute_tool(block.name, block.input, project_id)
                    tool_results_log.append({
                        "tool": block.name,
                        "input": block.input,
                        "result": result,
                    })
                    tool_result_blocks.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })

            api_messages.append({"role": "user", "content": tool_result_blocks})
        else:
            # Final text response
            final_text = ""
            for block in response.content:
                if block.type == "text":
                    final_text += block.text

            # Save assistant response
            db.create_message(
                conversation_id, "assistant", final_text,
                tool_calls=tool_results_log if tool_results_log else None,
            )

            return {
                "response": final_text,
                "conversation_id": conversation_id,
                "tool_results": tool_results_log if tool_results_log else None,
            }

    # Safety: if we hit max iterations
    return {
        "response": "I reached the maximum number of tool calls. Please try a simpler request.",
        "conversation_id": conversation_id,
        "tool_results": tool_results_log,
    }
