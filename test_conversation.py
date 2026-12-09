
from pathlib import Path
from hashlib import sha256

from backend.ingestion.document_loader import load_multiple_pdfs
from backend.ingestion.text_chunker import split_documents
from backend.retrieval.retriever import get_retriever
from backend.generation.conversation import ConversationManager


def get_document_id(file_path: str):
    source = str(Path(file_path))
    return sha256(source.encode("utf-8")).hexdigest()


# 1. Load documents
documents = load_multiple_pdfs("data/documents")
chunks = split_documents(documents)

# 2. Select the friend's resume
selected_pdf = "data/documents/research_paper.pdf"
document_id = get_document_id(selected_pdf)

# 3. Create retriever
retriever = get_retriever(
    chunks,
    document_id=document_id,
    k=5
)

# 4. Retrieve relevant context
question1 = "What machine learning projects has the candidate developed?"
results = retriever.invoke(question1)

context = "\n\n".join(
    f"""
Source: {doc.metadata.get('source', 'Unknown')}
Page: {doc.metadata.get('page_label', 'Unknown')}

Content:
{doc.page_content}
"""
    for doc in results
)

# 5. Initialize conversation manager
conversation = ConversationManager()

# 6. First question
answer1 = conversation.generate_response(question1, context)

print("\nQuestion 1:", question1)
print("\nAnswer 1:", answer1)

# 7. Follow-up question
question2 = "Which algorithms were used in the first project?"

# Rewrite follow-up into a standalone search query
search_query = conversation.rewrite_question(question2)

print("\nRewritten Search Query:", search_query)

# Retrieve fresh documents using the rewritten query
results2 = retriever.invoke(search_query)

# Prepare new context
context2 = "\n\n".join(
    f"""
Source: {doc.metadata.get('source', 'Unknown')}
Page: {doc.metadata.get('page_label', 'Unknown')}

Content:
{doc.page_content}
"""
    for doc in results2
)

# Generate answer using the new context
answer2 = conversation.generate_response(question2, context2)

print("\nQuestion 2:", question2)
print("\nAnswer 2:", answer2)
