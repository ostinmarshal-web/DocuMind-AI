
from sentence_transformers import CrossEncoder


# Load the pretrained reranking model
reranker_model = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


def rerank_documents(query, documents, top_n=3):

    if not documents:
        return []

    # Create question-document pairs
    pairs = [
        [query, document.page_content]
        for document in documents
    ]

    # Calculate relevance scores
    scores = reranker_model.predict(pairs)

    # Combine documents with their scores
    ranked_documents = sorted(
        zip(documents, scores),
        key=lambda item: item[1],
        reverse=True
    )

    # Return the highest-ranked documents with scores
    return ranked_documents[:top_n]
