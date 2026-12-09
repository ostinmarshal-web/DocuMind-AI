
from fastapi import FastAPI
from backend.api.routes import router

app = FastAPI(
    title="DocuMind-AI",
    description="Multi-document conversational RAG system",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "message": "Welcome to DocuMind-AI API",
        "status": "running"
    }
