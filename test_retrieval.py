
from backend.ingestion.document_loader import load_pdf
from backend.ingestion.text_chunker import split_documents
from backend.retrieval.retriever import get_retriever

# Load document
documents = load_pdf("data/documents/sample.pdf")

# Generate chunks
chunks = split_documents(documents)

# Initialize retriever
retriever = get_retriever(chunks)

# Ask a question
query = "What machine learning projects has the candidate developed?"

# Retrieve relevant documents
results = retriever.invoke(query)

print("Question:", query)
print("\nRetrieved Documents:", len(results))

for index, result in enumerate(results):

    print(f"\n{'=' * 60}")
    print(f"RESULT {index + 1}")
    print(f"{'=' * 60}")

    print("Content:", result.page_content)
    print("Source:", result.metadata.get("source"))
    print("Page:", result.metadata.get("page"))
