from backend.storage.vector_store import get_vector_store


CANONICAL_DOCUMENT_IDS = [
    "92a2e27565377ff7aeb646aec7b94a8ae60a1abe8db2e45aefca9a43b0c541ca",
    "462b0c3f54df1ce45dd4d249509e5a302b8abe692a0e0d3b8caf5cccecd0236e"
]


def inspect_chunks():

    vector_store = get_vector_store()

    stored_data = vector_store.get(
        where={
            "document_id": {
                "$in": CANONICAL_DOCUMENT_IDS
            }
        },
        include=["documents", "metadatas"]
    )

    print("\n===== CANONICAL DOCUMENT CHUNKS =====")

    for index, chunk_id in enumerate(stored_data["ids"]):

        metadata = stored_data["metadatas"][index]
        content = stored_data["documents"][index]

        print("\nChunk ID:", chunk_id)
        print("Document:", metadata.get("display_filename", metadata.get("source")))
        print("Document ID:", metadata.get("document_id"))
        print("Page:", metadata.get("page", "Unknown"))
        print("Content:", content)
        print("-" * 80)


if __name__ == "__main__":
    inspect_chunks()