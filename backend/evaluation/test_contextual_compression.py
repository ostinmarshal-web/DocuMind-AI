from langchain_core.documents import Document

from backend.retrieval.contextual_compressor import compress_document
from backend.storage.vector_store import get_vector_store


TEST_CASES = [

    {
        "question": "What technical skills are mentioned in Balavignesh's resume?",
        "expected_chunk_id": (
            "dae3c8b6cc85473ae6037b9232d45e5f89dade807394933f6319bd1a20d92b6e"
        )
    },

    {
        "question": "Which algorithms were used in Balavignesh's Sales Forecasting System?",
        "expected_chunk_id": (
            "79edd11b2d047f69f0e02061340788ea81e7abb7447c038d945557fc96201de4"
        )
    },

    {
        "question": "Which framework and model were used in the Plant Disease Prediction project?",
        "expected_chunk_id": (
            "dae3c8b6cc85473ae6037b9232d45e5f89dade807394933f6319bd1a20d92b6e"
        )
    }

]


def run_compression_test():

    vector_store = get_vector_store()

    print("\n===== MULTI-QUESTION COMPRESSION TEST =====")

    for index, test_case in enumerate(TEST_CASES, start=1):

        query = test_case["question"]
        expected_chunk_id = test_case["expected_chunk_id"]

        stored_data = vector_store.get(
            ids=[expected_chunk_id],
            include=["documents", "metadatas"]
        )

        if not stored_data["documents"]:
            print(f"\nTest {index}: Expected chunk not found.")
            continue

        original_content = stored_data["documents"][0]
        metadata = stored_data["metadatas"][0]

        document = Document(
            page_content=original_content,
            metadata=metadata
        )

        compressed_document = compress_document(
            query=query,
            document=document
        )

        print(f"\n{'=' * 65}")
        print(f"TEST {index}")
        print(f"Question: {query}")

        print(f"\nOriginal Length: {len(original_content)}")

        if compressed_document:

            compressed_content = compressed_document.page_content

            print(f"Compressed Length: {len(compressed_content)}")

            reduction = (
                1 - len(compressed_content) / len(original_content)
            ) * 100

            print(f"Compression Reduction: {reduction:.2f}%")

            print("\nCompressed Content:")
            print(compressed_content)

        else:
            print("No relevant content found.")

    print(f"\n{'=' * 65}")


if __name__ == "__main__":
    run_compression_test()