from typing import Iterable, List

from langchain_community.llms import Ollama
from langchain.docstore.document import Document

from app.ingestion import DocumentIngestionAgent
from app.rag import MemoryRagAgent
from app.settings import Settings


class NarrativeSummaryAgent:
    def __init__(self, llm: Ollama):
        self.llm = llm

    def answer(self, question: str, documents: List[Document]) -> str:
        if not documents:
            return "I don't have that in the document archive."

        context = "\n\n".join(doc.page_content for doc in documents)
        prompt = (
            "You are a family archive assistant. Answer only using the provided context. "
            "If the answer is not in the context, respond with: 'I don't have that in the document archive.'\n\n"
            f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
        )
        return self.llm.invoke(prompt).strip()


class OrchestratorAgent:
    def __init__(self, settings: Settings):
        self.ingestion_agent = DocumentIngestionAgent(settings.document_root)
        self.memory_agent = MemoryRagAgent(
            qdrant_url=settings.qdrant_url,
            collection_name=settings.collection_name,
            embedding_model=settings.embedding_model,
            ollama_base_url=settings.ollama_base_url,
        )
        self.narrative_agent = NarrativeSummaryAgent(
            Ollama(model=settings.ollama_model, base_url=settings.ollama_base_url, temperature=0),
        )

    def ingest(self, paths: Iterable[str] | None) -> dict:
        documents, skipped = self.ingestion_agent.ingest_paths(paths)
        stored = self.memory_agent.store_documents(documents)
        return {
            "stored_chunks": stored,
            "skipped": skipped,
        }

    def answer(self, question: str, k: int) -> dict:
        documents = self.memory_agent.retrieve(question, k)
        answer = self.narrative_agent.answer(question, documents)
        sources = [
            {
                "source": doc.metadata.get("source"),
                "language": doc.metadata.get("language"),
            }
            for doc in documents
        ]
        return {
            "answer": answer,
            "sources": sources,
        }
