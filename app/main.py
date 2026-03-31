from fastapi import FastAPI
from app.routers import projects, chat, images, memory, agents

app = FastAPI(
    title="AI Project Assistant",
    description="Chat with Claude, generate images, and organize project knowledge using AI agents.",
    version="1.0.0",
)

app.include_router(projects.router)
app.include_router(chat.router)
app.include_router(images.router)
app.include_router(memory.router)
app.include_router(agents.router)


@app.get("/health")
def health():
    return {"status": "ok"}
