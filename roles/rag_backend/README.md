# rag_backend

Deploys the Python RAG/agents backend, renders docker-compose, and manages the systemd unit. It is the brain-ish part.

## Defaults
- `rag_backend_port` / `rag_backend_bind_ip`: API listener settings.
- `rag_backend_model`: Ollama model for responses.
- `rag_backend_embedding_model`: Embedding model for vector storage.
