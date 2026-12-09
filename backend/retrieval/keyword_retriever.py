
from rank_bm25 import BM25Okapi


def get_keyword_retriever(documents, query, k=5):
    """
    Retrieve relevant document chunks using BM25 keyword search.
    """

    if not documents:
        return []

    # Tokenize document content
    tokenized_documents = [
        document.page_content.lower().split()
        for document in documents
    ]

    # Build BM25 index
    bm25 = BM25Okapi(tokenized_documents)

    # Tokenize user query
    tokenized_query = query.lower().split()

    # Calculate relevance scores
    scores = bm25.get_scores(tokenized_query)

    # Rank documents by relevance
    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    # Return top matching documents
    return [
        documents[index]
        for index in ranked_indices[:k]
        if scores[index] > 0
    ]
