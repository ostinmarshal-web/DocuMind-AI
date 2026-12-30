# ==========================================
# 1. IMPORTS: Loads tools for hashing, reading and splitting PDFs
# ==========================================
from hashlib import sha256

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

import store
from config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR


# ==========================================
# 2. DOCUMENT LOADER: Extracts text from PDF, one page at a time
# ==========================================
def load_pdf(file_path):
    return PyPDFLoader(str(file_path)).load()


# ==========================================
# 3. TEXT CHUNKER: Splits pages into small overlapping pieces
# ==========================================
def split_pages(pages):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    return splitter.split_documents(pages)


# ==========================================
# 4. INGESTION PIPELINE: Saves, reads, chunks and stores one uploaded PDF
# ==========================================
def ingest_pdf(file_bytes, filename):
    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    # The ID comes from the contents, so the same file is never indexed twice
    document_id = sha256(file_bytes).hexdigest()

    if store.document_exists(document_id):
        return {"document_id": document_id, "status": "already_indexed"}

    DATA_DIR.mkdir(exist_ok=True)
    pdf_path = DATA_DIR / f"{document_id}.pdf"
    pdf_path.write_bytes(file_bytes)

    try:
        pages = load_pdf(pdf_path)
        chunks = split_pages(pages)

        if not chunks:
            raise ValueError("No readable text found in the PDF.")

        # Metadata is used later for filtering, listing and citations
        for chunk in chunks:
            chunk.metadata["document_id"] = document_id
            chunk.metadata["filename"] = filename
            chunk.metadata["total_pages"] = len(pages)

        store.add_chunks(chunks, document_id)

    except Exception:
        # Remove anything half-saved, then report the original error
        store.delete_document(document_id)
        pdf_path.unlink(missing_ok=True)
        raise

    return {
        "document_id": document_id,
        "status": "indexed",
        "total_pages": len(pages),
        "total_chunks": len(chunks),
    }