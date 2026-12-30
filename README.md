
# DocuMind AI

A clean, modular Retrieval-Augmented Generation (RAG) web application that allows users to upload PDF documents and ask context-aware questions with page-level source citations. Built with **FastAPI, Streamlit, LangChain, OpenAI, and ChromaDB.**

## Key Features

- **PDF Ingestion & Duplicate Prevention:** Extracts text page-by-page using `pypdf` and generates a content-based SHA-256 hash (`document_id`) so identical PDFs are never re-indexed twice.

- **Semantic Vector Search:** Splits pages into overlapping chunks (`1000` characters with `100` overlap) and indexes OpenAI embeddings in a persistent **ChromaDB** collection configured with **cosine similarity**.

- **Context-Aware Follow-Up Rewriting:** Automatically rewrites ambiguous follow-up questions (e.g., *"Can you summarize it?"*) into standalone search queries using recent conversation history before querying the vector store.

- **Strict Grounding & Citations:** Constrains LLM answers strictly to retrieved document context using delimited `<context>` blocks to minimize hallucinations and returns exact source filenames and page numbers.

- **Decoupled Architecture:** Separates the REST API backend (`FastAPI`) from the interactive chat interface (`Streamlit`).

## Project Structure

```text
DocuMind-AI/
│
├── app.py              # Streamlit frontend UI (document upload, management, chat)
├── main.py             # FastAPI backend server (upload, list, delete, ask endpoints)
├── rag.py              # Query rewriting, semantic retrieval, and grounded LLM generation
├── store.py            # ChromaDB vector store initialization, indexing, and search
├── ingest.py           # PDF text extraction, content hashing, and page-level chunking
├── config.py           # Centralized model names, chunking parameters, and file paths
├── requirements.txt    # Python dependencies
└── .env                # Environment variables (OPENAI_API_KEY)
```

## How It Works

1. **Ingestion Flow:** `Upload PDF` → `Extract Page Text` → `Hash File Content (Deduplication)` → `Chunk Text` → `Generate OpenAI Embeddings` → `Store in ChromaDB`

2. **Question Flow:** `User Question` → `Rewrite Follow-Up (if chat history exists)` → `Cosine Similarity Top-K Search` → `Grounded Prompt + <context>` → `LLM Answer + Page Citations`

## Local Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/ostinmarshal-web/DocuMind-AI
cd DocuMind-AI
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and add your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key
```

### 5. Run the Application

Open two terminals in the project root:

**Terminal 1 — Start the FastAPI Backend:**

```bash
uvicorn main:app --reload
```

**Terminal 2 — Start the Streamlit Frontend:**

```bash
streamlit run app.py
```

Open your browser to `http://localhost:8501` to upload PDFs and start chatting.

## Future Improvements

- **Hybrid Search & Reranking:** Combine dense vector search with sparse keyword retrieval (BM25 + Reciprocal Rank Fusion) and a cross-encoder reranker to improve exact-match accuracy for codes, acronyms and proper nouns.

- **Authentication & Rate Limiting:** Add user authentication, per-user document isolation and strict file-size validation for multi-user deployment.
