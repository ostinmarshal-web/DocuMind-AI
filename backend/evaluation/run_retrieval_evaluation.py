
from hashlib import sha256
import json

from backend.evaluation.ground_truth import EVALUATION_DATASET
from backend.evaluation.retrieval_evaluation import evaluate_retrieval
from backend.evaluation.answer_evaluation import evaluate_answer
from backend.retrieval.retriever import hybrid_search
from backend.generation.llm_generator import generate_answer


def get_chunk_id(document):
    original_chunk_id = document.metadata.get("original_chunk_id")

    if original_chunk_id:
        return original_chunk_id

    source = str(document.metadata.get("source", "unknown"))
    page = str(document.metadata.get("page", "unknown"))

    unique_text = f"{source}|{page}|{document.page_content}"

    return sha256(unique_text.encode("utf-8")).hexdigest()


def run_evaluation():
    all_retrieval_metrics = []
    all_answer_metrics = []
    evaluation_records = []

    print("\nDOCUMIND-AI RETRIEVAL EVALUATION")
    print("=" * 50)

    for index, sample in enumerate(EVALUATION_DATASET, start=1):

        question = sample["question"]
        document_ids = sample["document_ids"]
        relevant_ids = set(sample["relevant_chunk_ids"])
        question_type = sample["question_type"]
        expected_answer = sample["expected_answer"]

        print(f"\n\nTEST CASE {index}/{len(EVALUATION_DATASET)}")
        print("-" * 50)
        print(f"Question: {question}")
        print(f"Question Type: {question_type}")

        # Retrieve relevant chunks from the specified documents
        retrieved_documents = hybrid_search(
            query=question,
            document_ids=document_ids,
            k=5
        )

        # Build context for answer generation
        context = "\n\n".join(
            f"""
Source: {document.metadata.get('source', 'Unknown')}
Page: {document.metadata.get('page_label', document.metadata.get('page', 'Unknown'))}
Content:
{document.page_content}
"""
            for document in retrieved_documents
        )

        # Generate an answer using the retrieved context
        generated_answer = generate_answer(
            question=question,
            context=context
        )

        print("\nExpected Answer:")
        print(expected_answer)

        print("\nGenerated Answer:")
        print(generated_answer)

        # Evaluate answer quality
        answer_metrics = evaluate_answer(
            question=question,
            expected_answer=expected_answer,
            generated_answer=generated_answer,
            context=context,
            question_type=question_type
        )

        answer_scores = {
            metric: result["score"]
            for metric, result in answer_metrics.items()
        }

        all_answer_metrics.append(answer_scores)

        print("\n===== ANSWER QUALITY EVALUATION =====")

        for metric, result in answer_metrics.items():

            score = result["score"]

            if score is None:
                print(f"{metric}: N/A")
            else:
                print(f"{metric}: {score}/5")

            print(f"Reason: {result['reason']}")

        # Calculate retrieval metrics only for answerable questions
        retrieved_ids = [
            get_chunk_id(document)
            for document in retrieved_documents
        ]

        retrieval_results = None

        if question_type == "answerable":

            retrieval_results = evaluate_retrieval(
                retrieved_ids=retrieved_ids,
                relevant_ids=relevant_ids,
                k=5
            )

            all_retrieval_metrics.append(retrieval_results)

            print("\n===== RETRIEVAL EVALUATION =====")
            print(f"Retrieved chunks: {len(retrieved_ids)}")
            print(f"Relevant chunks: {len(relevant_ids)}")
            print(f"Metrics: {retrieval_results}")

        else:

            print("\n===== UNANSWERABLE QUESTION EVALUATION =====")
            print("Retrieval metrics skipped: no relevant chunks are defined.")
            print(f"Retrieved chunks: {len(retrieved_ids)}")

        # Store individual test results
        evaluation_records.append({
            "question": question,
            "question_type": question_type,
            "document_ids": document_ids,
            "expected_answer": expected_answer,
            "generated_answer": generated_answer,
            "retrieval_metrics": retrieval_results,
            "answer_quality_metrics": answer_metrics
        })

    # Calculate average retrieval metrics
    if all_retrieval_metrics:

        average_retrieval_metrics = {
            metric: round(
                sum(result[metric] for result in all_retrieval_metrics)
                / len(all_retrieval_metrics),
                4
            )
            for metric in [
                "precision_at_k",
                "recall_at_k",
                "mrr"
            ]
        }

        print("\n\n===== AVERAGE RETRIEVAL METRICS =====")

        for metric, value in average_retrieval_metrics.items():
            print(f"{metric}: {value}")

    else:
        average_retrieval_metrics = {}

    # Calculate average answer quality metrics
    if all_answer_metrics:

        average_answer_metrics = {}

        for metric in [
            "answer_correctness",
            "faithfulness",
            "citation_accuracy"
        ]:

            valid_scores = [
                result[metric]
                for result in all_answer_metrics
                if result[metric] is not None
            ]

            if valid_scores:
                average_answer_metrics[metric] = round(
                    sum(valid_scores) / len(valid_scores),
                    2
                )
            else:
                average_answer_metrics[metric] = None

        print("\n\n===== AVERAGE ANSWER QUALITY METRICS =====")

        for metric, value in average_answer_metrics.items():

            if value is None:
                print(f"{metric}: N/A")
            else:
                print(f"{metric}: {value}/5")

    else:
        average_answer_metrics = {}

    # Save evaluation report
    evaluation_report = {
        "total_questions": len(EVALUATION_DATASET),
        "evaluation_records": evaluation_records,
        "average_retrieval_metrics": average_retrieval_metrics,
        "average_answer_quality_metrics": average_answer_metrics
    }

    with open(
        "evaluation_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            evaluation_report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nEvaluation report saved to evaluation_results.json")


if __name__ == "__main__":
    run_evaluation()
