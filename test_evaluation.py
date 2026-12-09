from backend.evaluation.retrieval_evaluation import evaluate_retrieval

# Simulated retrieval results
retrieved_ids = ["chunk_1", "chunk_2", "chunk_3", "chunk_4"]

# Expected relevant chunks
relevant_ids = {"chunk_2", "chunk_4"}

results = evaluate_retrieval(
    retrieved_ids=retrieved_ids,
    relevant_ids=relevant_ids,
    k=4
)

print("Evaluation Results:")
print(results)