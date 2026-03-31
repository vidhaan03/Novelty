"""Tool definitions for Claude's tool use."""

TOOLS = [
    {
        "name": "save_memory",
        "description": "Save a piece of information to the project's memory. Use this to persist important knowledge, decisions, or context that should be available in future conversations.",
        "input_schema": {
            "type": "object",
            "properties": {
                "key": {
                    "type": "string",
                    "description": "A short identifier for this memory entry (e.g. 'tech_stack', 'main_goal')"
                },
                "value": {
                    "type": "string",
                    "description": "The information to remember"
                },
                "category": {
                    "type": "string",
                    "description": "Category for organization: 'brief', 'decisions', 'research', 'general'",
                    "enum": ["brief", "decisions", "research", "general"]
                }
            },
            "required": ["key", "value"]
        }
    },
    {
        "name": "recall_memory",
        "description": "Retrieve stored memory entries for this project. Use this to check what you already know before responding.",
        "input_schema": {
            "type": "object",
            "properties": {
                "key": {
                    "type": "string",
                    "description": "Specific key to look up. If omitted, returns all memories."
                },
                "category": {
                    "type": "string",
                    "description": "Filter by category",
                    "enum": ["brief", "decisions", "research", "general"]
                }
            },
            "required": []
        }
    },
    {
        "name": "generate_image",
        "description": "Generate an image based on a text prompt. The image will be stored and linked to the current project.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "A detailed description of the image to generate"
                }
            },
            "required": ["prompt"]
        }
    },
    {
        "name": "analyze_image",
        "description": "Analyze a previously generated image using AI vision. Provide the image ID and optionally a specific question about the image.",
        "input_schema": {
            "type": "object",
            "properties": {
                "image_id": {
                    "type": "string",
                    "description": "The UUID of the image to analyze"
                },
                "question": {
                    "type": "string",
                    "description": "A specific question about the image (default: general description)"
                }
            },
            "required": ["image_id"]
        }
    },
    {
        "name": "list_project_images",
        "description": "List all images generated for the current project.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_project_brief",
        "description": "Retrieve the current project's brief including title, description, goals, and other details.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
]
