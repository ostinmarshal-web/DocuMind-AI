
import streamlit as st
import requests

# Page configuration
st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide"
)

# Backend URL
API_URL = "http://127.0.0.1:8000"

# Application title
st.title("📚 DocuMind AI")
st.caption("Your intelligent multi-document conversational assistant")

st.divider()

# Sidebar
with st.sidebar:
    st.header("Document Management")

    st.info("Upload and manage your PDF documents here.")

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"]
    )

    if st.button("Upload Document", use_container_width=True):
        if uploaded_file is not None:
            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    "application/pdf"
                )
            }

            try:
                response = requests.post(
                    f"{API_URL}/upload",
                    files=files,
                    timeout=120
                )

                if response.status_code == 200:
                    result = response.json()
                    st.success(result["message"])
                    st.json(result)
                else:
                    st.error(response.text)

            except requests.RequestException as error:
                st.error(f"Backend connection failed: {error}")

        else:
            st.warning("Please select a PDF first.")

# Main application area
# Display uploaded documents
st.header("Uploaded Documents")

try:
    response = requests.get(f"{API_URL}/documents", timeout=30)

    if response.status_code == 200:
        data = response.json()
        documents = data.get("documents", [])

        if documents:
            for document in documents:
                col1, col2 = st.columns([4, 1])

                with col1:
                    st.write(f"📄 {document['filename']}")
                    st.caption(
                        f"Pages: {document['total_pages']} | "
                        f"Chunks: {document['total_chunks']}"
                    )

                with col2:
                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{document['document_id']}"
                    ):
                        try:
                            delete_response = requests.delete(
                                f"{API_URL}/documents/{document['document_id']}",
                                timeout=30
                            )

                            if delete_response.status_code == 200:
                                st.success("Document deleted successfully!")
                                st.rerun()
                            else:
                                st.error(delete_response.text)

                        except requests.RequestException as error:
                            st.error(f"Backend connection failed: {error}")
        else:
            st.info("No documents uploaded yet.")

    else:
        st.error("Unable to retrieve documents.")

except requests.RequestException:
    st.error("Could not connect to the backend.")

# Document selection
st.divider()
st.header("Ask Your Documents")
st.subheader("Select a Document")

if documents:
    # Select multiple documents
    selected_documents = st.multiselect(
        "Choose PDFs to chat with:",
        documents,
        format_func=lambda doc: (
            f"{doc['filename']} "
            f"({doc['document_id'][:8]})"
        )
    )

    selected_document_ids = [
        document["document_id"]
        for document in selected_documents
    ]

    if selected_documents:
        st.success(
            f"{len(selected_documents)} document(s) selected."
        )
    else:
        st.info("Select at least one PDF to start chatting.")

else:
    st.info("Upload a PDF to start chatting.")

# Chat interface
st.divider()
st.subheader("Chat with Your Document")

if selected_documents:
    # Track selected documents
    if "active_document_ids" not in st.session_state:
        st.session_state.active_document_ids = selected_document_ids

    # Reset conversation when document selection changes
    if st.session_state.active_document_ids != selected_document_ids:
        st.session_state.messages = []
        st.session_state.session_id = None
        st.session_state.active_document_ids = selected_document_ids.copy()

# Initialize conversation state
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "session_id" not in st.session_state:
        st.session_state.session_id = None
    # Chat management controls
    col1, col2 = st.columns(2)

    with col1:
        if st.button("➕ New Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.session_id = None
            st.rerun()

    with col2:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.session_id = None
            st.rerun()
    # Display previous messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    question = st.chat_input("Ask a question about your document...")

    if question:
        st.session_state.messages.append(
            {"role": "user", "content": question}
        )

        with st.chat_message("user"):
            st.markdown(question)

        payload = {
            "question": question,
            "document_ids": selected_document_ids,
            "session_id": st.session_state.session_id
        }

        try:
            response = requests.post(
                f"{API_URL}/ask",
                json=payload,
                timeout=120
            )

            if response.status_code == 200:
                result = response.json()
                answer = result["answer"]
                # Display source citations
                sources = result.get("sources", [])

                if sources:
                    with st.expander("📚 View Sources", expanded=False):
                        for source in sources:
                            filename = source.get("filename", "Unknown")

                            # Remove UUID prefix from stored filename
                            if "_" in filename:
                                filename = filename.split("_", 1)[1]

                            page = source.get("page", "Unknown")

                            st.markdown(
                                f"**Source:** {filename}  \n"
                                f"**Page:** {page}"
                            )
                else:
                    st.caption("No source information available.")

                st.session_state.session_id = result["session_id"]

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

                with st.chat_message("assistant"):
                    st.markdown(answer)

            else:
                st.error(response.text)

        except requests.RequestException as error:
            st.error(f"Backend connection failed: {error}")