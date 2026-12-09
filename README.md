# DocuMind AI

**A Multi-Document Conversational RAG System**

DocuMind AI is an AI-powered document question-answering system that enables users to upload multiple PDF documents, retrieve relevant information, ask questions and compare information across documents using Retrieval-Augmented Generation (RAG).

## Key Features

- **PDF Document Ingestion:** Upload and process PDF documents.
- **Semantic Search:** Retrieve relevant information using vector embeddings.
- **Hybrid Retrieval:** Combine semantic search and BM25 keyword retrieval.
- **Reranking:** Improve retrieval relevance using a CrossEncoder model.
- **Contextual Compression:** Reduce irrelevant retrieved content.
- **Conversational Memory:** Maintain context across follow-up questions.
- **Multi-Document Comparison:** Identify common information across selected documents.
- **Source Citations:** Display supporting document names and page numbers.
- **REST API:** Access backend functionality through FastAPI.
- **Interactive Interface:** Use the application through Streamlit.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| LLM | OpenAI GPT-4o-mini |
| Embeddings | OpenAI text-embedding-3-small |
| RAG Framework | LangChain |
| Vector Database | ChromaDB |
| Keyword Retrieval | BM25 |
| Reranking | Sentence Transformers CrossEncoder |
| Backend | FastAPI |
| Frontend | Streamlit |
| PDF Processing | PyPDF |
| Environment Management | Python dotenv |


## Application Screenshots

### Main Interface
![DocuMind Main Interface](screenshots/documind-main-interface.png)

### Document Question Answering
![DocuMind Question Answering](screenshots/documind-question-answering.png)

### Multi-Document Comparison
![DocuMind Document Comparison](screenshots/documind-document-comparison.png)

### Unanswerable Query Handling
![DocuMind Unanswerable Query](screenshots/documind-unanswerable-query.png)

### FastAPI Documentation
![DocuMind API Documentation](screenshots/documind-api-documentation.png)


## Architecture

1. **Document Ingestion:** Load PDF documents and extract their text.
2. **Text Chunking:** Split extracted content into manageable chunks.
3. **Embedding Generation:** Convert text chunks into vector embeddings.
4. **Vector Storage:** Store embeddings and document metadata in ChromaDB.
5. **Hybrid Retrieval:** Retrieve candidate chunks using semantic and keyword search.
6. **Reranking:** Reorder retrieved chunks according to relevance.
7. **Contextual Compression:** Filter retrieved content to retain relevant information.
8. **Answer Generation:** Generate grounded answers using the retrieved context and an LLM.
9. **Citation Generation:** Provide source document and page references.

## Project Structure

```text
DocuMind-AI/
├── backend/
│   ├── api/
│   ├── embeddings/
│   ├── evaluation/
│   ├── generation/
│   ├── ingestion/
│   ├── retrieval/
│   └── storage/
├── frontend/
│   └── app.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
├── EVALUATION.md
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd DocuMind-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

Never commit your actual `.env` file or API key.

## Running the Application

Start the FastAPI backend:

```bash
uvicorn main:app --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

In a separate terminal, start the Streamlit frontend:

```bash
streamlit run frontend/app.py
```

Open the application:

```text
http://localhost:8501
```

## Evaluation

The system was evaluated using 10 questions, covering answerable and unanswerable queries.

See [EVALUATION.md](EVALUATION.md) for retrieval performance and answer-quality metrics.

## Future Improvements

- Persistent conversation history.
- Improved retrieval evaluation with a larger dataset.
- Support for additional document formats.
- Enhanced document comparison capabilities.

## Author

**Ostin Marshal**  
AI/ML Engineer | Generative AI | RAG Applications

- **LinkedIn:** [Ostin Marshal](https://www.linkedin.com/in/ostin-marshal-24973734b)
- **GitHub:** [ostinmarshal-web](https://github.com/ostinmarshal-web)
