from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    document_root: str = os.getenv("DOCUMENT_ROOT", "/data/documents")
    embeddings_cache: str = os.getenv("EMBEDDINGS_CACHE", "/data/embeddings")
    qdrant_url: str = os.getenv("QDRANT_URL", "http://qdrant:6333")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://host.docker.internal:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3")
    collection_name: str = os.getenv("RAG_COLLECTION", "family_documents")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    log_path: str = os.getenv("LOG_PATH", "")
