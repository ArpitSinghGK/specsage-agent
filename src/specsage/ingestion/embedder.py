"""Embedding connector.

Anthropic does not expose an embeddings endpoint, so embeddings run on a
local, open-source sentence-transformers model. This keeps the only paid
API key requirement scoped to Claude itself, and avoids a second vendor
key for a project whose data is already structured and modest in size.
"""

from __future__ import annotations

from functools import lru_cache

from sentence_transformers import SentenceTransformer


class Embedder:
    """Thin wrapper so the rest of the app depends on our interface, not the library."""

    def __init__(self, model_name: str) -> None:
        self._model = _load_model(model_name)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._model.encode(texts, show_progress_bar=False, normalize_embeddings=True).tolist()

    def embed_query(self, text: str) -> list[float]:
        return self._model.encode([text], show_progress_bar=False, normalize_embeddings=True)[0].tolist()

    @property
    def dimension(self) -> int:
        return self._model.get_sentence_embedding_dimension()


@lru_cache
def _load_model(model_name: str) -> SentenceTransformer:
    return SentenceTransformer(model_name)
