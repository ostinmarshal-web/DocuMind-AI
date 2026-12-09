
from hashlib import sha256

from rank_bm25 import BM25Okapi

from backend.evaluation.ground_truth import EVALUATION_DATASET
from backend.storage.vector_store import (
    get_vector_store,
    get_document_chunks
)
from backend.retrieval.reranker import reranker_model
from backend.retrieval.contextual_compressor import compress_document


# Select Test Case 2: Sales Forecasting
test_case = EVALUATION_DATASET[4]

query = test_case["question"]
document_ids = test_case["document_ids"]
relevant_chunk_ids = set(test_case["relevant_chunk_ids"])

candidate_k = 15


def get_chunk_id(document):

    source = str(document.metadata.get("source", "unknown"))
    page = str(document.metadata.get("page", "unknown"))

    unique_text = f"{source}|{page}|{document.page_content}"

    return sha256(
        unique_text.encode("utf-8")
    ).hexdigest()


def print_results(title, results):

    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)

    if not results:
        print("No results found.")
        return

    for rank, item in enumerate(results, start=1):

        document = item[0] if isinstance(item, tuple) else item
        score = item[1] if isinstance(item, tuple) else None

        chunk_id = (
            document.metadata.get("original_chunk_id")
            or get_chunk_id(document)
        )

        print(f"\nRank: {rank}")
        print(f"Chunk ID: {chunk_id}")
        print(f"Relevant: {chunk_id in relevant_chunk_ids}")
        print(f"Source: {document.metadata.get('source')}")
        print(f"Page: {document.metadata.get('page')}")

        if score is not None:
            print(f"Score: {score}")

        print(f"Content: {document.page_content[:700]}")


print("\nQUERY:")
print(query)


# --------------------------------------------------
# 1. SEMANTIC SEARCH
# --------------------------------------------------

vector_store = get_vector_store()

document_filter = {
    "document_id": {"$in": document_ids}
}

semantic_results = vector_store.similarity_search_with_score(
    query,
    k=candidate_k,
    filter=document_filter
)

print_results(
    "STAGE 1 - SEMANTIC SEARCH (Chroma)",
    semantic_results
)


# --------------------------------------------------
# 2. BM25 KEYWORD SEARCH
# --------------------------------------------------

candidate_documents = get_document_chunks(document_ids)

tokenized_documents = [
    document.page_content.lower().split()
    for document in candidate_documents
]

bm25 = BM25Okapi(tokenized_documents)

tokenized_query = query.lower().split()

bm25_scores = bm25.get_scores(tokenized_query)

ranked_indices = sorted(
    range(len(bm25_scores)),
    key=lambda index: bm25_scores[index],
    reverse=True
)

keyword_results = [
    (candidate_documents[index], bm25_scores[index])
    for index in ranked_indices[:candidate_k]
    if bm25_scores[index] > 0
]

print_results(
    "STAGE 2 - BM25 KEYWORD SEARCH",
    keyword_results
)


# --------------------------------------------------
# 3. RECIPROCAL RANK FUSION (RRF)
# --------------------------------------------------

scores = {}
documents = {}

for result_list in [
    [item[0] for item in semantic_results],
    [item[0] for item in keyword_results]
]:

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


ranked_keys = sorted(
    scores,
    key=scores.get,
    reverse=True
)

fused_documents = [
    (documents[key], scores[key])
    for key in ranked_keys[:candidate_k]
]

print_results(
    "STAGE 3 - RECIPROCAL RANK FUSION",
    fused_documents
)


# --------------------------------------------------
# 4. CROSS-ENCODER RERANKING
# --------------------------------------------------

pairs = [
    [query, document.page_content]
    for document, score in fused_documents
]

cross_encoder_scores = reranker_model.predict(pairs)

reranked_results = sorted(
    zip(
        [document for document, score in fused_documents],
        cross_encoder_scores
    ),
    key=lambda item: item[1],
    reverse=True
)[:5]

print_results(
    "STAGE 4 - CROSS-ENCODER RERANKING",
    reranked_results
)


# --------------------------------------------------
# 5. CONTEXTUAL COMPRESSION
# --------------------------------------------------

compressed_results = []

for document, score in reranked_results:

    compressed_document = compress_document(
        query,
        document
    )

    if compressed_document is None:
        compressed_document = document

    compressed_document.metadata["original_chunk_id"] = get_chunk_id(document)

    compressed_results.append(
        (compressed_document, score)
    )


print_results(
    "STAGE 5 - CONTEXTUAL COMPRESSION",
    compressed_results
)


print("\n" + "=" * 80)
print("RETRIEVAL DIAGNOSTIC COMPLETED")
print("=" * 80)
