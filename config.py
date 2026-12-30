# ==========================================
# 1. IMPORTS: Loads tools for file paths and secret keys
# ==========================================
from pathlib import Path

from dotenv import load_dotenv

# ==========================================
# 2. ENVIRONMENT: Reads the OpenAI API key from the .env file
# ==========================================
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# ==========================================
# 3. STORAGE PATHS: Sets where PDFs and vectors are saved
# ==========================================
DATA_DIR = BASE_DIR / "data"
VECTORSTORE_DIR = BASE_DIR / "vectorstore"
COLLECTION_NAME = "documind_cosine"

# ==========================================
# 4. MODELS: Names the embedding model and the answering model
# ==========================================
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-4o-mini"

# ==========================================
# 5. RAG SETTINGS: Controls chunk size, overlap and search results
# ==========================================
CHUNK_SIZE = 1000      # maximum characters per chunk
CHUNK_OVERLAP = 100    # characters that neighbouring chunks may share
TOP_K = 5              # chunks retrieved for each question