from langchain_core.documents import Document
from backend.retrieval.reranker import rerank_documents


query = "Which machine learning algorithms were used for sales forecasting?"

documents = [
    Document(
        page_content="The project used XGBoost and Random Forest to predict future sales."
    ),
    Document(
        page_content="The candidate has experience in Python, Flask and SQL."
    ),
    Document(
        page_content="The project used CNN and MobileNet for plant disease classification."
    )
]

ranked_documents = rerank_documents(
    query=query,
    documents=documents,
    top_n=3
)

print("\nReranked Documents:")
print("=" * 50)

for rank, document in enumerate(ranked_documents, start=1):
    print(f"\nRank {rank}:")
    print(document.page_content)