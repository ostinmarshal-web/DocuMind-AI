
from backend.ingestion.document_loader import load_pdf
from backend.ingestion.text_chunker import split_documents

# Load PDF
file_path = "data/documents/sample.pdf"

documents = load_pdf(file_path)

print("Original document pages:", len(documents))

# Split documents
chunks = split_documents(documents)

print("Total chunks generated:", len(chunks))

# Display chunks
for index, chunk in enumerate(chunks):

    print(f"\n{'=' * 60}")
    print(f"CHUNK {index + 1}")
    print(f"{'=' * 60}")

    print("Metadata:", chunk.metadata)
    print("Content:", chunk.page_content)
