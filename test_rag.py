
from pathlib import Path
from hashlib import sha256

from backend.ingestion.document_loader import load_multiple_pdfs
from backend.ingestion.text_chunker import split_documents
from backend.retrieval.retriever import hybrid_search
from backend.generation.llm_generator import generate_answer


def get_document_id(file_path: str):
    source = str(Path(file_path))
    return sha256(source.encode("utf-8")).hexdigest()


# 1. Load all PDF documents
documents = load_multiple_pdfs("data/documents")

# 2. Split documents into chunks
chunks = split_documents(documents)

# 3. Select the PDF
selected_pdf = "data/documents/a0c98f44a19540da9f1ec89dfe5f14d1_M_Balavignesh_Resume.pdf"
document_id = get_document_id(selected_pdf)

# 4. Ask a question
question = "What machine learning projects has the candidate developed?"

# 5. Retrieve relevant documents using hybrid search
results = hybrid_search(
    query=question,
    document_ids=[document_id],
    k=5
)

# 7. Prepare context
context = "\n\n".join(
    f"""
Source: {document.metadata.get('source', 'Unknown')}
Page: {document.metadata.get('page_label', 'Unknown')}

Content:
{document.page_content}
"""
    for document in results
)

# 8. Generate answer
answer = generate_answer(question, context)

print("\nQuestion:", question)
print("\nDocuMind AI Answer:\n")
print(answer)
