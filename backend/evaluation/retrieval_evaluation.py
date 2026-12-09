
def precision_at_k(retrieved_ids, relevant_ids, k=5):
    """
    Calculate Precision@K.
    """
    retrieved = retrieved_ids[:k]

    if k <= 0:
        return 0.0

    relevant_count = sum(
        1 for doc_id in retrieved
        if doc_id in relevant_ids
    )

    return relevant_count / k


def recall_at_k(retrieved_ids, relevant_ids, k=5):
    """
    Calculate Recall@K.
    """
    if not relevant_ids:
        return 0.0

    retrieved = retrieved_ids[:k]

    relevant_count = sum(
        1 for doc_id in retrieved
        if doc_id in relevant_ids
    )

    return relevant_count / len(relevant_ids)


def mean_reciprocal_rank(retrieved_ids, relevant_ids):
    """
    Calculate Reciprocal Rank for a single query.
    """
    for rank, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in relevant_ids:
            return 1 / rank

    return 0.0


def evaluate_retrieval(retrieved_ids, relevant_ids, k=5):
    """
    Calculate all retrieval metrics.
    """

    precision = precision_at_k(
        retrieved_ids,
        relevant_ids,
        k
    )

    recall = recall_at_k(
        retrieved_ids,
        relevant_ids,
        k
    )

    mrr = mean_reciprocal_rank(
        retrieved_ids,
        relevant_ids
    )

    return {
        "precision_at_k": round(precision, 4),
        "recall_at_k": round(recall, 4),
        "mrr": round(mrr, 4)
    }
