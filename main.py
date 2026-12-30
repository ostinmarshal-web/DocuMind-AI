# ==========================================
# 1. IMPORTS: Loads FastAPI, data validation and our own modules
# ==========================================
from typing import Literal

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

import ingest
import rag
import store

# ==========================================
# 2. APP SETUP: Creates the API application
# ==========================================
app = FastAPI(title="DocuMind-AI")


# ==========================================
# 3. REQUEST MODELS: Defines and checks the data sent with a question
# ==========================================
class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class QuestionRequest(BaseModel):
    question: str
    document_ids: list[str]
    history: list[Message] = []


# ==========================================
# 4. HEALTH CHECK: Confirms that the server is running
# ==========================================
@app.get("/")
def health_check():
    return {"status": "running"}


# ==========================================
# 5. UPLOAD ENDPOINT: Receives a PDF and indexes it
# ==========================================
@app.post("/upload")
def upload_document(file: UploadFile = File(...)):
    try:
        return ingest.ingest_pdf(file.file.read(), file.filename)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Processing failed: {error}")


# ==========================================
# 6. LIST ENDPOINT: Returns all indexed documents
# ==========================================
@app.get("/documents")
def list_documents():
    return store.list_documents()


# ==========================================
# 7. DELETE ENDPOINT: Removes one document
# ==========================================
@app.delete("/documents/{document_id}")
def delete_document(document_id: str):
    deleted_chunks = store.delete_document(document_id)

    if deleted_chunks == 0:
        raise HTTPException(status_code=404, detail="Document not found.")

    return {"deleted_chunks": deleted_chunks}


# ==========================================
# 8. ASK ENDPOINT: Answers a question about the selected documents
# ==========================================
@app.post("/ask")
def ask_question(request: QuestionRequest):
    question = request.question.strip()

    if not question or not request.document_ids:
        raise HTTPException(
            status_code=400, detail="Enter a question and select a document."
        )

    history = [message.model_dump() for message in request.history]

    try:
        return rag.ask(question, request.document_ids, history)
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Question failed: {error}")