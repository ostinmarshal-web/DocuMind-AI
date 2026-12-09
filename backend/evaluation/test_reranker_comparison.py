
from backend.retrieval.reranker import reranker_model
from backend.storage.vector_store import get_vector_store


def run_comparison():

    query = "Which algorithms were used in Balavignesh's Sales Forecasting System?"

    expected_chunk_id = (
        "79edd11b2d047f69f0e02061340788ea81e7abb7447c038d945557fc96201de4"
    )

    vector_store = get_vector_store()

    stored_data = vector_store.get(
        ids=[expected_chunk_id],
        include=["documents"]
    )

    full_chunk = stored_data["documents"][0]

    focused_text = (
        "Sales Forecasting System. "
        "Developed a Sales Forecasting System using XGBoost "
        "and Random Forest to predict future sales, achieving "
        "7.07% WAPE and deploying an interactive Streamlit dashboard."
    )

    full_score = reranker_model.predict(
        [[query, full_chunk]]
    )[0]

    focused_score = reranker_model.predict(
        [[query, focused_text]]
    )[0]

    print("\n===== RERANKER COMPARISON =====")

    print(f"\nFull Chunk Score: {float(full_score):.4f}")
    print(f"Focused Text Score: {float(focused_score):.4f}")


if __name__ == "__main__":
    run_comparison()
