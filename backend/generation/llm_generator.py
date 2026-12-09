import re

from backend.generation.comparison import (
    extract_technical_skills,
    find_common_skills
)
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()


def generate_answer(question: str, context: str):
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

def generate_answer(question: str, context: str):

    # Handle common technical skills comparison questions
    question_lower = question.lower()

    is_skills_comparison = (
        "technical skills" in question_lower
        and any(
            keyword in question_lower
            for keyword in ["common", "both", "shared"]
        )
    )

    if is_skills_comparison:

        skills_by_source = extract_technical_skills(context)

        common_skills = find_common_skills(skills_by_source)

        if len(skills_by_source) < 2 or not common_skills:
            return "I couldn't find this information in the uploaded documents."

        answer = (
            "The technical skills common to both documents are:\n\n"
            + "\n".join(f"- {skill}" for skill in common_skills)
        )

        sections = re.split(r"(?=Source: )", context)
        citations = set()

        for section in sections:

            source_match = re.search(r"Source:\s*(.+)", section)
            page_match = re.search(r"Page:\s*(.+)", section)

            if source_match and page_match:
                source = source_match.group(1).strip()

                if source in skills_by_source:
                    page = page_match.group(1).strip()
                    citations.add(
                        f"[Source: {source}, Page: {page}]"
                    )

        answer += "\n\n" + "\n".join(sorted(citations))

        return answer

    # Your existing LLM generation starts here
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    
    prompt = f"""
You are DocuMind AI, a precise document-based question-answering assistant.

Your task is to answer the user's question using only the information
provided in the retrieved context.

INSTRUCTIONS:

1. Answer the question clearly, accurately, and directly.

2. Include all relevant details available in the retrieved context.
   Do not omit important information when the question asks for
   multiple items, skills, technologies, algorithms, or comparisons.

3. For questions asking for lists, identify and include every
   relevant item supported by the context.


4. For comparison questions involving multiple documents:
   - Locate the explicitly labelled information requested
     in each document.
   - For technical skills, use the complete
     "Technical Skills" list from each resume.
   - Do not use the summary section as a substitute
     for the technical skills list.
   - Compare the two complete lists item by item.
   - Include every skill that appears in both lists.
   - Preserve the original skill names exactly.
   - Before responding, verify that no common skill
     has been omitted.


5. Do not add assumptions, fabricated details, or information
   from outside the supplied context.

6. If the requested information is unavailable or insufficient
   in the context, respond exactly:
   "I couldn't find this information in the uploaded documents."

7. Cite the source document and page number for factual claims.
   Use the source metadata provided in the context.

8. Never invent document names, page numbers, or citations.

9. Keep the response concise while ensuring completeness.

CITATION FORMAT:
[Source: filename, Page: page_number]

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""


    response = llm.invoke(prompt)

    return response.content
