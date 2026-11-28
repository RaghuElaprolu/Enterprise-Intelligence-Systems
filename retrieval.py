from __future__ import annotations
from typing import Any
from .schema_docs import SCHEMA_DOCUMENTS
from .config import CHROMA_PATH, EMBEDDING_MODEL

class SentenceTransformerEmbedder:
    def __init__(self, model_name: str = EMBEDDING_MODEL):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = self.model.encode(texts, normalize_embeddings=True)
        return [v.tolist() for v in vectors]

class SchemaRetriever:
    """Chroma-backed vector retrieval over curated schema documents."""
    def __init__(self, collection_name: str = "sap_schema", embedder=None):
        import chromadb
        self.client = chromadb.PersistentClient(path=str(CHROMA_PATH))
        self.collection = self.client.get_or_create_collection(
            name=collection_name, metadata={"hnsw:space": "cosine"}
        )
        self.embedder = embedder or SentenceTransformerEmbedder()

    def index_documents(self, documents: list[dict[str, Any]] | None = None) -> int:
        docs = documents or SCHEMA_DOCUMENTS
        ids = [d["id"] for d in docs]
        self.collection.upsert(
            ids=ids,
            documents=[d["text"] for d in docs],
            metadatas=[d["metadata"] for d in docs],
            embeddings=self.embedder.embed([d["text"] for d in docs])
        )
        return len(docs)

    def search(self, query: str, top_k: int = 4) -> list[dict[str, Any]]:
        if not query.strip():
            raise ValueError("query must not be empty")
        result = self.collection.query(
            query_embeddings=self.embedder.embed([query]),
            n_results=max(1, min(top_k, 10))
        )
        rows = []
        for i, doc in enumerate(result["documents"][0]):
            rows.append({
                "id": result["ids"][0][i],
                "text": doc,
                "metadata": result["metadatas"][0][i],
                "distance": result["distances"][0][i]
            })
        return rows
