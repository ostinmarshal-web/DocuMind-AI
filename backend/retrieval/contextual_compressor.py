from langchain_core.documents import Document
from sentence_transformers import SentenceTransformer
import re

# Load the pretrained sentence embedding model
semantic_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)
SIMILARITY_THRESHOLD = 0.25
def normalize_text(text):

    # Join words split by PDF line wrapping
    text = re.sub(r'-\n\s*', '-', text)

    # Join remaining wrapped lines
    text = re.sub(r'\s*\n\s*', ' ', text)

    # Normalize repeated whitespace
    text = re.sub(r'\s+', ' ', text)

    return text.strip()

def calculate_similarity(query, sentences):

    if not sentences:
        return []

    # Generate embeddings for the query and sentences
    embeddings = semantic_model.encode(
        [query] + sentences,
        normalize_embeddings=True
    )

    query_embedding = embeddings[0]
    sentence_embeddings = embeddings[1:]

    # Calculate cosine similarity
    similarities = sentence_embeddings @ query_embedding

    return similarities.tolist()

def compress_document(query, document):

    # Normalize PDF-extracted text
    content = normalize_text(document.page_content)

    # Split normalized text into individual sentences
    sentences = re.split(
        r'(?<=[.!?])\s+',
        content
    )

    # Calculate semantic similarity between query and sentences
    similarity_scores = calculate_similarity(
        query,
        sentences
    )

    # Keep sentences above the similarity threshold
    similarity_threshold = SIMILARITY_THRESHOLD

    relevant_sentences = [
        sentence
        for sentence, score in zip(sentences, similarity_scores)
        if score >= similarity_threshold
    ]

    if not relevant_sentences:
        return None

    compressed_content = " ".join(relevant_sentences)

    return Document(
        page_content=compressed_content,
        metadata=document.metadata.copy()
    )
