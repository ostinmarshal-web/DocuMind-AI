# ==========================================
# 1. IMPORTS: Loads tools for embeddings and the vector database
# ==========================================
from functools import lru_cache

from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

from config import (
    COLLECTION_NAME,
    DATA_DIR,
    EMBEDDING_MODEL,
    TOP_K,
    VECTORSTORE_DIR,
)


# ==========================================
# 2. VECTOR DATABASE: Connects to ChromaDB once and reuses the connection
# ==========================================
@lru_cache(maxsize=1)
def get_vector_store():
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=OpenAIEmbeddings(model=EMBEDDING_MODEL),
        persist_directory=str(VECTORSTORE_DIR),
        collection_metadata={"hnsw:space": "cosine"},
    )


# ==========================================
# 3. DUPLICATE CHECK: Tells whether a PDF is already indexed
# ==========================================
def document_exists(document_id):
    result = get_vector_store().get(
        where={"document_id": document_id}, limit=1, include=[]
    )
    return bool(result["ids"])


# ==========================================
# 4. SAVE CHUNKS: Turns chunks into embeddings and stores them
# ==========================================
def add_chunks(chunks, document_id):
    ids = [f"{document_id}-{number}" for number in range(len(chunks))]
    get_vector_store().add_documents(documents=chunks, ids=ids)


# ==========================================
# 5. LIST DOCUMENTS: Builds the document list from chunk metadata
# ==========================================
def list_documents():
    result = get_vector_store().get(include=["metadatas"])
    documents = {}

    for metadata in result["metadatas"]:
        document = documents.setdefault(
            metadata["document_id"],
            {
                "document_id": metadata["document_id"],
                "filename": metadata["filename"],
                "total_pages": metadata["total_pages"],
                "total_chunks": 0,
            },
        )
        document["total_chunks"] += 1

    return list(documents.values())


# ==========================================
# 6. DELETE DOCUMENT: Removes a PDF and all of its chunks
# ==========================================
def delete_document(document_id):
    vector_store = get_vector_store()
    ids = vector_store.get(where={"document_id": document_id}, include=[])["ids"]

    if ids:
        vector_store.delete(ids=ids)
        (DATA_DIR / f"{document_id}.pdf").unlink(missing_ok=True)

    return len(ids)


# ==========================================
# 7. VECTOR SEARCH: Finds the chunks closest in meaning to the question
# ==========================================
def search(query, document_ids, k=TOP_K):
    return get_vector_store().similarity_search(
        query,
        k=k,
        filter={"document_id": {"$in": document_ids}},
    )