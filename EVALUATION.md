
# DocuMind AI — Evaluation Results

## Evaluation Overview

The RAG system was evaluated using a dataset of 10 questions covering document retrieval, answer generation, and source citation.

- Total questions: 10
- Answerable questions: 8
- Unanswerable questions: 2

## Retrieval Performance

| Metric | Result |
|---|---:|
| Precision@5 | 0.225 |
| Recall@5 | 1.000 |
| Mean Reciprocal Rank (MRR) | 0.7292 |

## Answer Quality

| Metric | Score |
|---|---:|
| Answer Correctness | 4.9 / 5 |
| Faithfulness | 4.9 / 5 |
| Citation Accuracy | 5.0 / 5 |

## Evaluation Summary

- The system successfully retrieved relevant information from the evaluation documents.
- Generated answers demonstrated strong factual correctness and faithfulness to retrieved context.
- Source citations accurately identified supporting documents and page numbers.
- The system correctly handled questions for which the requested information was unavailable.

## Notes

These results are based on a small evaluation dataset and should be interpreted as preliminary performance measurements. Retrieval metrics depend on the relevance labels used in the evaluation dataset.
