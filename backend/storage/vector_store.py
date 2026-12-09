
from hashlib import sha256

from langchain_chroma import Chroma
from langchain_core.documents import Document

from backend.embeddings.embedding_generator import get_embedding_model


# Persistent database location
PERSIST_DIRECTORY = "./vectorstore"

# Collection name
COLLECTION_NAME = "documind_documents"


def get_vector_store():

    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=PERSIST_DIRECTORY
    )

    return vector_store


def create_vector_store(chunks: list[Document]):

    vector_store = get_vector_store()

    existing_ids = set(vector_store.get()["ids"])

    new_documents = []
    new_ids = []

    for chunk in chunks:

        source = str(chunk.metadata.get("source", "unknown"))
        page = str(chunk.metadata.get("page", "unknown"))

        # Generate document ID
        document_id = sha256(
            source.encode("utf-8")
        ).hexdigest()

        chunk.metadata["document_id"] = document_id

        # Generate unique chunk ID
        unique_text = f"{source}|{page}|{chunk.page_content}"

        chunk_id = sha256(
            unique_text.encode("utf-8")
        ).hexdigest()

        if chunk_id not in existing_ids:
            new_documents.append(chunk)
            new_ids.append(chunk_id)
            existing_ids.add(chunk_id)

    # Store new chunks
    if new_documents:

        vector_store.add_documents(
            documents=new_documents,
            ids=new_ids
        )

    print(f"New chunks stored: {len(new_documents)}")
    print(f"Total chunks in database: {vector_store._collection.count()}")

    return vector_store

def delete_document_chunks(document_id: str):

    vector_store = get_vector_store()

    # Find chunks belonging to this document
    stored_chunks = vector_store.get(
        where={"document_id": document_id},
        include=["metadatas"]
    )

    chunk_ids = stored_chunks["ids"]

    # Delete only the matching chunks
    if chunk_ids:
        vector_store.delete(ids=chunk_ids)

    return len(chunk_ids)


def get_document_chunks(document_ids: list[str]):

    vector_store = get_vector_store()

    if not document_ids:
        return []

    # Fetch chunks belonging to selected documents
    stored_data = vector_store.get(
        where={
            "document_id": {"$in": document_ids}
        },
        include=["documents", "metadatas"]
    )

    # Convert stored data into LangChain Documents
    documents = []

    for content, metadata in zip(
        stored_data["documents"],
        stored_data["metadatas"]
    ):
        documents.append(
            Document(
                page_content=content,
                metadata=metadata
            )
        )

    return documents
