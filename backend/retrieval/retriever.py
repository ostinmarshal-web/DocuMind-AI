from hashlib import sha256

from backend.retrieval.contextual_compressor import (
    compress_document
)

from backend.storage.vector_store import (
    get_vector_store,
    get_document_chunks
)

from backend.retrieval.keyword_retriever import (
    get_keyword_retriever
)

from backend.retrieval.reranker import (
    rerank_documents
)


def get_retriever(document_id=None, k=5):

    vector_store = get_vector_store()

    search_kwargs = {"k": k}

    if isinstance(document_id, list):
        if document_id:
            search_kwargs["filter"] = {
                "document_id": {"$in": document_id}
            }

    elif document_id:
        search_kwargs["filter"] = {
            "document_id": document_id
        }

    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs=search_kwargs
    )


def hybrid_search(query, document_ids, k=5):

    vector_store = get_vector_store()

    # Retrieve a larger candidate pool
    candidate_k = k * 3

    document_filter = {
        "document_id": {"$in": document_ids}
    }

    # Semantic search
    semantic_results = vector_store.similarity_search(
        query,
        k=candidate_k,
        filter=document_filter
    )

    # BM25 keyword search
    candidate_documents = get_document_chunks(document_ids)

    keyword_results = get_keyword_retriever(
        candidate_documents,
        query,
        k=candidate_k
    )

    # Reciprocal Rank Fusion
    scores = {}
    documents = {}

    for result_list in [semantic_results, keyword_results]:

        for rank, document in enumerate(result_list):

            key = (
                document.metadata.get("source", ""),
                document.metadata.get("page", ""),
                document.page_content
            )

            scores[key] = scores.get(key, 0) + (
                1 / (60 + rank + 1)
            )

            documents[key] = document

    # Sort candidates using RRF scores
    ranked_keys = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    fused_documents = [
        documents[key]
        for key in ranked_keys[:candidate_k]
    ]

    # Cross-Encoder reranking
    reranked_results = rerank_documents(
        query=query,
        documents=fused_documents,
        top_n=k
    )

    # Preserve original chunk IDs before compression
    for document, score in reranked_results:

        document.metadata["original_chunk_id"] = sha256(
            (
                f"{document.metadata.get('source', 'unknown')}|"
                f"{document.metadata.get('page', 'unknown')}|"
                f"{document.page_content}"
            ).encode("utf-8")
        ).hexdigest()

    

    compressed_documents = []

    for document, score in reranked_results:

        compressed_document = compress_document(
            query,
            document
        )

        if compressed_document is not None:
            compressed_documents.append(compressed_document)
        else:
            compressed_documents.append(document)

    return compressed_documents
