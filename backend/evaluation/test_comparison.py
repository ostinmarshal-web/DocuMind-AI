from backend.retrieval.retriever import hybrid_search
from backend.generation.comparison import extract_technical_skills
from backend.generation.comparison import (
    extract_technical_skills,
    find_common_skills
)

BALAVIGNESH_ID = (
    "92a2e27565377ff7aeb646aec7b94a8ae60a1abe8db2e45aefca9a43b0c541ca"
)

OSTIN_ID = (
    "462b0c3f54df1ce45dd4d249509e5a302b8abe692a0e0d3b8caf5cccecd0236e"
)


def test_comparison_extraction():

    question = (
        "What technical skills are common to both "
        "Balavignesh and Ostin Marshal?"
    )

    retrieved_documents = hybrid_search(
        query=question,
        document_ids=[BALAVIGNESH_ID, OSTIN_ID],
        k=5
    )

    context = "\n\n".join(
        f"""
Source: {document.metadata.get('source', 'Unknown')}
Page: {document.metadata.get('page_label', document.metadata.get('page', 'Unknown'))}
Content:
{document.page_content}
"""
        for document in retrieved_documents
    )

    skills_by_source = extract_technical_skills(context)
    common_skills = find_common_skills(skills_by_source)

    print("\n===== COMMON TECHNICAL SKILLS =====")
    for skill in common_skills:
        print("-", skill)

    print("\n===== EXTRACTED TECHNICAL SKILLS =====")

    for source, skills in skills_by_source.items():
        print(f"\nDocument: {source}")
        print("Skills:", skills)


if __name__ == "__main__":
    test_comparison_extraction()