# ==========================================
# 1. IMPORTS: Loads Streamlit for the UI and requests to call the API
# ==========================================
import requests
import streamlit as st

# ==========================================
# 2. PAGE SETUP: Sets the title and the backend address
# ==========================================
API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="DocuMind AI", page_icon="📚", layout="wide")
st.title("📚 DocuMind AI")
st.caption("Chat with your PDF documents")


# ==========================================
# 3. API HELPER: Sends a request and shows any error in one place
# ==========================================
def call_api(method, path, **kwargs):
    try:
        response = requests.request(method, f"{API_URL}{path}", timeout=120, **kwargs)
    except requests.RequestException:
        st.error("Could not reach the backend. Is it running?")
        return None

    if not response.ok:
        st.error(response.text)
        return None

    return response.json()


# ==========================================
# 4. CHAT MEMORY: Keeps messages while the browser session is open
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.selected_ids = []


# ==========================================
# 5. SOURCE DISPLAY: Shows the files and pages behind an answer
# ==========================================
def show_sources(sources):
    if sources:
        with st.expander("📚 Sources"):
            for source in sources:
                st.text(f"{source['filename']} (page {source['page']})")


# ==========================================
# 6. UPLOAD SIDEBAR: Lets the user add a new PDF
# ==========================================
with st.sidebar:
    st.header("Upload")
    uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"])

    if st.button("Upload Document") and uploaded_file:
        files = {"file": (uploaded_file.name, uploaded_file.getvalue())}

        with st.spinner("Indexing..."):
            result = call_api("POST", "/upload", files=files)

        if result and result["status"] == "indexed":
            st.success("Document indexed.")
        elif result:
            st.info("This document is already indexed.")


# ==========================================
# 7. DOCUMENT LIST: Shows uploaded files with delete buttons
# ==========================================
documents = call_api("GET", "/documents") or []

with st.sidebar:
    st.header("Your documents")

    for document in documents:
        st.text(f"📄 {document['filename']} ({document['total_pages']} pages)")

        if st.button("Delete", key=document["document_id"]):
            if call_api("DELETE", f"/documents/{document['document_id']}"):
                st.rerun()


# ==========================================
# 8. DOCUMENT PICKER: Chooses which files to chat with
# ==========================================
names = {d["document_id"]: d["filename"] for d in documents}

selected_ids = st.multiselect(
    "Documents to chat with", list(names), format_func=names.get
)

# A different selection starts a new chat
if selected_ids != st.session_state.selected_ids:
    st.session_state.messages = []
    st.session_state.selected_ids = selected_ids

if st.button("New Chat"):
    st.session_state.messages = []


# ==========================================
# 9. CHAT HISTORY: Redraws earlier messages and their sources
# ==========================================
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        show_sources(message.get("sources"))


# ==========================================
# 10. CHAT INPUT: Sends a question and displays the answer
# ==========================================
question = st.chat_input("Ask a question", disabled=not selected_ids)

if question:
    with st.chat_message("user"):
        st.markdown(question)

    payload = {
        "question": question,
        "document_ids": selected_ids,
        "history": [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages
        ],
    }

    with st.spinner("Thinking..."):
        result = call_api("POST", "/ask", json=payload)

    if result:
        with st.chat_message("assistant"):
            st.markdown(result["answer"])
            show_sources(result["sources"])

        st.session_state.messages += [
            {"role": "user", "content": question},
            {"role": "assistant", "content": result["answer"], "sources": result["sources"]},
        ]