
from backend.ingestion.document_loader import load_pdf
from backend.ingestion.text_chunker import split_documents
from backend.embeddings.embedding_generator import get_embedding_model

# Load PDF
documents = load_pdf("data/documents/sample.pdf")

# Split into chunks
chunks = split_documents(documents)

print("Total chunks:", len(chunks))

# Initialize embedding model
embedding_model = get_embedding_model()

# Generate embeddings
texts = [chunk.page_content for chunk in chunks]

vectors = embedding_model.embed_documents(texts)

print("Total embeddings generated:", len(vectors))

# Inspect first embedding
print("\nFirst embedding:")
print("Vector dimensions:", len(vectors[0]))
print("First 10 values:", vectors[0][:10])
