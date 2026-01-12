from typing import List

from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Qdrant
from langchain.docstore.document import Document
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams


class MemoryRagAgent:
    def __init__(self, qdrant_url: str, collection_name: str, embedding_model: str, ollama_base_url: str):
        self.embeddings = OllamaEmbeddings(
            model=embedding_model,
            base_url=ollama_base_url,
        )
        self.client = QdrantClient(url=qdrant_url)
        self.collection_name = collection_name
        self._ensure_collection()
        self.vectorstore = Qdrant(
            client=self.client,
            collection_name=self.collection_name,
            embeddings=self.embeddings,
        )

    def _ensure_collection(self) -> None:
        collections = self.client.get_collections().collections
        existing = {collection.name for collection in collections}
        if self.collection_name in existing:
            return
        vector_size = len(self.embeddings.embed_query("collection init"))
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )

    def store_documents(self, documents: List[Document]) -> int:
        if not documents:
            return 0
        self.vectorstore.add_documents(documents)
        return len(documents)

    def retrieve(self, question: str, k: int) -> List[Document]:
        return self.vectorstore.similarity_search(question, k=k)
