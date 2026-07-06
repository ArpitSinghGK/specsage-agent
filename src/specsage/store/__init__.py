from specsage.store.vector_store import VectorStore, ScoredDocument
from specsage.store.faiss_store import FaissVectorStore
from specsage.store.pinecone_store import PineconeVectorStore

__all__ = ["VectorStore", "ScoredDocument", "FaissVectorStore", "PineconeVectorStore", "build_vector_store"]


def build_vector_store(backend: str, **kwargs) -> VectorStore:
    """Factory so the API/CLI can pick FAISS or Pinecone from config, not code."""
    if backend == "faiss":
        return FaissVectorStore(kwargs["dimension"], kwargs["index_path"])
    if backend == "pinecone":
        return PineconeVectorStore(
            api_key=kwargs["api_key"],
            environment=kwargs["environment"],
            index_name=kwargs["index_name"],
            dimension=kwargs["dimension"],
        )
    raise ValueError(f"Unknown vector store backend: {backend!r}")
