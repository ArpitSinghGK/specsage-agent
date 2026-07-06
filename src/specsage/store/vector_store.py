"""Vector store interface. FAISS and Pinecone are interchangeable connectors."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ScoredDocument:
    id: str
    text: str
    metadata: dict
    score: float


class VectorStore(ABC):
    """Common contract every vector store connector implements."""

    @abstractmethod
    def upsert(self, ids: list[str], embeddings: list[list[float]], texts: list[str], metadatas: list[dict]) -> None:
        """Insert or update vectors for the given document ids."""

    @abstractmethod
    def query(self, embedding: list[float], top_k: int = 4) -> list[ScoredDocument]:
        """Return the top_k most similar documents to the query embedding."""

    @abstractmethod
    def count(self) -> int:
        """Number of vectors currently stored."""
