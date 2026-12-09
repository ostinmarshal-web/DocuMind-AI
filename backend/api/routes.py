from backend.storage.vector_store import delete_document_chunks
from datetime import datetime
from backend.ingestion.document_loader import load_pdf
from backend.storage.vector_store import get_vector_store
from hashlib import sha256
from backend.generation.conversation import ConversationManager
from pydantic import BaseModel
from backend.retrieval.retriever import hybrid_search
from backend.generation.llm_generator import generate_answer
from pathlib import Path
from hashlib import sha256
from uuid import uuid4
import shutil


from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.ingestion.document_loader import load_pdf
from backend.ingestion.text_chunker import split_documents
from backend.storage.vector_store import create_vector_store


router = APIRouter()
class QuestionRequest(BaseModel):
    question: str
    document_ids: list[str]
    session_id: str | None = None
# Store separate conversation managers for each session
conversation_sessions = {}

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "DocuMind-AI",
        "message": "API is running successfully"
    }


@router.get("/documents")

@router.get("/documents")
def list_documents():

    upload_directory = Path("data/documents")

    if not upload_directory.exists():
        return {
            "status": "success",
            "total_documents": 0,
            "documents": []
        }

    vector_store = get_vector_store()
    documents = []

    for pdf_path in sorted(upload_directory.glob("*.pdf")):

        stored_filename = pdf_path.name
        original_filename = stored_filename.split("_", 1)[-1]

        document_id = sha256(
            str(pdf_path).encode("utf-8")
        ).hexdigest()

        file_size = pdf_path.stat().st_size

        upload_date = datetime.fromtimestamp(
            pdf_path.stat().st_mtime
        ).isoformat(timespec="seconds")

        try:
            total_pages = len(load_pdf(str(pdf_path)))

            stored_chunks = vector_store.get(
                where={"document_id": document_id},
                include=["metadatas"]
            )

            total_chunks = len(stored_chunks["ids"])

            processing_status = (
                "processed" if total_chunks > 0 else "not indexed"
            )

        except Exception:
            total_pages = None
            total_chunks = 0
            processing_status = "error"

        documents.append({
            "filename": original_filename,
            "document_id": document_id,
            "file_size_bytes": file_size,
            "upload_date": upload_date,
            "total_pages": total_pages,
            "total_chunks": total_chunks,
            "processing_status": processing_status
        })

    return {
        "status": "success",
        "total_documents": len(documents),
        "documents": documents
    }


@router.post("/upload")
def upload_document(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    upload_directory = Path("data/documents")
    upload_directory.mkdir(parents=True, exist_ok=True)

    original_filename = Path(file.filename).name
    saved_filename = f"{uuid4().hex}_{original_filename}"
    saved_path = upload_directory / saved_filename

    try:
        with saved_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Generate the same document ID used by ChromaDB
        document_id = sha256(
            str(saved_path).encode("utf-8")
        ).hexdigest()

        documents = load_pdf(str(saved_path))

        # Preserve the original uploaded filename in metadata
        for document in documents:
            document.metadata["display_filename"] = original_filename
        chunks = split_documents(documents)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in the PDF."
            )

        create_vector_store(chunks)

        return {
            "status": "success",
            "message": "PDF uploaded and processed successfully.",
            "filename": original_filename,
            "document_id": document_id,
            "total_pages": len(documents),
            "total_chunks": len(chunks)
        }

    except HTTPException:
        if saved_path.exists():
            saved_path.unlink()
        raise

    except Exception as error:
        if saved_path.exists():
            saved_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )

    finally:
        file.file.close()



@router.post("/ask")

def ask_question(request: QuestionRequest):

    question = request.question.strip()
    document_ids = sorted(set(request.document_ids))

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    if not document_ids:
        raise HTTPException(
            status_code=400,
            detail="Select at least one document."
        )

    try:
        # Create or retrieve conversation session
        session_id = request.session_id or str(uuid4())

        if session_id not in conversation_sessions:
            conversation_sessions[session_id] = {
                "manager": ConversationManager(),
                "document_ids": document_ids
            }

        session = conversation_sessions[session_id]

        # Prevent a session from switching document selections
        if session["document_ids"] != document_ids:
            raise HTTPException(
                status_code=400,
                detail="This session is associated with a different document selection."
            )

        conversation_manager = session["manager"]

        # Rewrite follow-up questions using chat history
        search_query = conversation_manager.rewrite_question(question)

        # Retrieve relevant chunks using Hybrid Search
        retrieved_documents = hybrid_search(
            query=search_query,
            document_ids=document_ids,
            k=5
        )

        if not retrieved_documents:
            raise HTTPException(
                status_code=404,
                detail="No relevant information found in the selected documents."
            )

        # Prepare context and source information
        context_parts = []
        sources = []

        for document in retrieved_documents:

            source = document.metadata.get(
                "display_filename",
                Path(document.metadata.get("source", "unknown")).name
            )

            page = document.metadata.get("page_label")

            if page is None:
                page = int(document.metadata.get("page", 0)) + 1

            context_parts.append(
                f"Source: {source}\n"
                f"Page: {page}\n"
                f"Content: {document.page_content}"
            )

            source_info = {
                "filename": source,
                "page": page
            }

            if source_info not in sources:
                sources.append(source_info)

        context = "\n\n".join(context_parts)

        # Generate conversational answer
        answer = conversation_manager.generate_response(
            question=question,
            context=context
        )

        return {
            "status": "success",
            "session_id": session_id,
            "question": question,
            "answer": answer,
            "sources": sources
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Question processing failed: {str(error)}"
        )


@router.delete("/documents/{document_id}")
def delete_document(document_id: str):

    upload_directory = Path("data/documents")

    # Find the PDF using its document ID
    target_file = None

    for pdf_path in upload_directory.glob("*.pdf"):

        current_document_id = sha256(
            str(pdf_path).encode("utf-8")
        ).hexdigest()

        if current_document_id == document_id:
            target_file = pdf_path
            break

    if target_file is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    try:
        # Delete associated chunks from ChromaDB
        deleted_chunks = delete_document_chunks(document_id)

        # Delete the physical PDF
        target_file.unlink()

        # Remove associated conversation sessions
        deleted_sessions = 0

        for session_id, session in list(conversation_sessions.items()):
            if session["document_id"] == document_id:
                del conversation_sessions[session_id]
                deleted_sessions += 1

        return {
            "status": "success",
            "message": "Document deleted successfully.",
            "document_id": document_id,
            "deleted_chunks": deleted_chunks,
            "deleted_sessions": deleted_sessions
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document deletion failed: {str(error)}"
        )

@router.get("/sessions/{session_id}")
def get_session(session_id: str):

    # Check whether the session exists
    if session_id not in conversation_sessions:
        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    session = conversation_sessions[session_id]

    conversation_manager = session["manager"]

    return {
        "status": "success",
        "session_id": session_id,
        "document_id": session["document_id"],
        "message_count": len(conversation_manager.chat_history),
        "conversation_history": conversation_manager.chat_history
    }


@router.delete("/sessions/{session_id}")
def delete_session(session_id: str):

    # Check whether the session exists
    if session_id not in conversation_sessions:
        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    # Remove the conversation session
    del conversation_sessions[session_id]

    return {
        "status": "success",
        "message": "Conversation session deleted successfully.",
        "session_id": session_id
    }
