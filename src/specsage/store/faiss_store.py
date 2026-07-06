"""FAISS-backed vector store — the default, zero-infra connector."""

from __future__ import annotations

import pickle
from pathlib import Path

import faiss
import numpy as np

from specsage.store.vector_store import ScoredDocument, VectorStore


class FaissVectorStore(VectorStore):
    """Local, on-disk FAISS index. Good fit for a single-tenant product catalog."""

    def __init__(self, dimension: int, index_path: Path) -> None:
        self.dimension = dimension
        self.index_path = Path(index_path)
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self._docstore: dict[int, tuple[str, str, dict]] = {}  # faiss row -> (id, text, metadata)
        self._index = self._load_or_create()

    def upsert(self, ids: list[str], embeddings: list[list[float]], texts: list[str], metadatas: list[dict]) -> None:
        vectors = np.array(embeddings, dtype="float32")
        start_row = self._index.ntotal
        self._index.add(vectors)
        for offset, (doc_id, text, metadata) in enumerate(zip(ids, texts, metadatas)):
            self._docstore[start_row + offset] = (doc_id, text, metadata)
        self._persist()

    def query(self, embedding: list[float], top_k: int = 4) -> list[ScoredDocument]:
        if self._index.ntotal == 0:
            return []
        vector = np.array([embedding], dtype="float32")
        scores, rows = self._index.search(vector, min(top_k, self._index.ntotal))
        results: list[ScoredDocument] = []
        for score, row in zip(scores[0], rows[0]):
            if row == -1 or row not in self._docstore:
                continue
            doc_id, text, metadata = self._docstore[row]
            results.append(ScoredDocument(id=doc_id, text=text, metadata=metadata, score=float(score)))
        return results

    def count(self) -> int:
        return self._index.ntotal

    def _load_or_create(self) -> faiss.Index:
        index_file = self.index_path.with_suffix(".faiss")
        docstore_file = self.index_path.with_suffix(".pkl")
        if index_file.exists() and docstore_file.exists():
            self._docstore = pickle.loads(docstore_file.read_bytes())
            return faiss.read_index(str(index_file))
        return faiss.IndexFlatIP(self.dimension)

    def _persist(self) -> None:
        index_file = self.index_path.with_suffix(".faiss")
        docstore_file = self.index_path.with_suffix(".pkl")
        faiss.write_index(self._index, str(index_file))
        docstore_file.write_bytes(pickle.dumps(self._docstore))
