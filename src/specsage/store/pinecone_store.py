"""Pinecone-backed vector store — pluggable alternative for multi-instance deployments.

FAISS (the default) is a single-file, zero-infra index that's a great fit for
one website's catalog. Once the deployment needs a managed, horizontally
scalable index (multiple regions, very large catalogs, blue/green re-indexing),
swap ``vector_store_backend=pinecone`` in ``.env`` — the ``VectorStore``
interface is identical, so nothing else in the app changes.
"""

from __future__ import annotations

from specsage.store.vector_store import ScoredDocument, VectorStore


class PineconeVectorStore(VectorStore):
    """Thin connector around the Pinecone client. Wired, not fully implemented.

    TODO: install `pinecone-client`, then replace the stub bodies below with
    real calls (`Pinecone(api_key=...).Index(index_name)` etc.) once a
    Pinecone project + API key are provisioned.
    """

    def __init__(self, api_key: str, environment: str, index_name: str, dimension: int) -> None:
        if not api_key:
            raise RuntimeError(
                "PINECONE_API_KEY is not set. Provision a Pinecone project and set "
                "PINECONE_API_KEY / PINECONE_ENVIRONMENT in .env before selecting this backend."
            )
        self.api_key = api_key
        self.environment = environment
        self.index_name = index_name
        self.dimension = dimension
        self._client = self._connect()

    def upsert(self, ids: list[str], embeddings: list[list[float]], texts: list[str], metadatas: list[dict]) -> None:
        vectors = [
            {"id": doc_id, "values": embedding, "metadata": {**metadata, "text": text}}
            for doc_id, embedding, text, metadata in zip(ids, embeddings, texts, metadatas)
        ]
        self._client.upsert(vectors=vectors)

    def query(self, embedding: list[float], top_k: int = 4) -> list[ScoredDocument]:
        response = self._client.query(vector=embedding, top_k=top_k, include_metadata=True)
        return [
            ScoredDocument(
                id=match["id"],
                text=match["metadata"].get("text", ""),
                metadata={k: v for k, v in match["metadata"].items() if k != "text"},
                score=match["score"],
            )
            for match in response.get("matches", [])
        ]

    def count(self) -> int:
        stats = self._client.describe_index_stats()
        return stats.get("total_vector_count", 0)

    def _connect(self):
        try:
            from pinecone import Pinecone
        except ImportError as exc:  # pragma: no cover - exercised only when backend is selected
            raise RuntimeError(
                "pinecone-client is not installed. Run `pip install pinecone-client` to use the Pinecone backend."
            ) from exc

        client = Pinecone(api_key=self.api_key)
        if self.index_name not in [idx["name"] for idx in client.list_indexes()]:
            client.create_index(name=self.index_name, dimension=self.dimension, metric="cosine")
        return client.Index(self.index_name)
