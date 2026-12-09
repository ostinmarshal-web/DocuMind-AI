
from hashlib import sha256

from backend.storage.vector_store import create_vector_store
from backend.ingestion.document_loader import load_multiple_pdfs
from backend.ingestion.text_chunker import split_documents


# Load documents and initialize the existing vector store
documents = load_multiple_pdfs("data/documents")
chunks = split_documents(documents)

vector_store = create_vector_store(chunks)

# Retrieve existing records
records = vector_store.get(include=["metadatas"])

updated_metadatas = []

# Add document_id to existing metadata
for metadata in records["metadatas"]:

    source = str(metadata.get("source", "unknown"))

    document_id = sha256(
        source.encode("utf-8")
    ).hexdigest()

    updated_metadata = dict(metadata)
    updated_metadata["document_id"] = document_id

    updated_metadatas.append(updated_metadata)


# Update metadata without regenerating embeddings
if records["ids"]:
    vector_store._collection.update(
        ids=records["ids"],
        metadatas=updated_metadatas
    )

print("\nMetadata migration completed!")

# Verify the updated records
updated_records = vector_store.get(include=["metadatas"])

for index, metadata in enumerate(updated_records["metadatas"]):
    print(f"\nRecord {index + 1}")
    print("Source:", metadata.get("source"))
    print("Document ID:", metadata.get("document_id"))
