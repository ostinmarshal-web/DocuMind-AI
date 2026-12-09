
from backend.ingestion.document_loader import load_pdf
from backend.ingestion.text_chunker import split_documents
from backend.storage.vector_store import create_vector_store

# Load PDF
documents = load_pdf("data/documents/sample.pdf")

# Generate chunks
chunks = split_documents(documents)

print("Total chunks generated:", len(chunks))

# Store chunks in ChromaDB
vector_store = create_vector_store(chunks)

print("\nVector database created successfully!")

# Test semantic search
query = "What information is available in this document?"

results = vector_store.similarity_search(
    query,
    k=3
)

print("\nRetrieved results:")

for index, result in enumerate(results):

    print(f"\nResult {index + 1}")
    print("Metadata:", result.metadata)
    print("Content:", result.page_content[:300])
