
import json

from langchain_openai import ChatOpenAI


def evaluate_answer(
    question,
    expected_answer,
    generated_answer,
    context,
    question_type="answerable"
):

    evaluator = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    prompt = f"""
You are an expert evaluator assessing a document-based
question-answering system.

Evaluate the generated answer using the question,
expected answer, and retrieved context.

QUESTION:
{question}

QUESTION TYPE:
{question_type}

EXPECTED ANSWER:
{expected_answer}

GENERATED ANSWER:
{generated_answer}

RETRIEVED CONTEXT:
{context}

Evaluate these three dimensions:

1. answer_correctness:
Does the generated answer accurately convey the expected answer?
For unanswerable questions, evaluate whether the system correctly
abstains instead of inventing information.

2. faithfulness:
Are the factual claims in the generated answer supported
by the retrieved context?

3. citation_accuracy:
Do the cited source document and page number exist in
the retrieved context, and do they support the answer?

Scoring scale:
1 = Very poor
2 = Poor
3 = Partially correct
4 = Good
5 = Excellent

Return only a valid JSON object using this structure:

{{
    "answer_correctness": {{
        "score": 1,
        "reason": "Explanation"
    }},
    "faithfulness": {{
        "score": 1,
        "reason": "Explanation"
    }},
    "citation_accuracy": {{
        "score": 1,
        "reason": "Explanation"
    }}
}}
"""

    response = evaluator.invoke(prompt)

    result = json.loads(response.content)

    # Citation accuracy is not applicable when
    # the question is unanswerable.
    if question_type == "unanswerable":

        result["citation_accuracy"] = {
            "score": None,
            "reason": (
                "Not applicable: the system correctly handles "
                "an unanswerable question without providing "
                "factual citations."
            )
        }

    return result
