from pathlib import Path

from specsage.store.faiss_store import FaissVectorStore


def test_faiss_upsert_and_query_roundtrip(tmp_path: Path) -> None:
    store = FaissVectorStore(dimension=3, index_path=tmp_path / "index")

    store.upsert(
        ids=["a", "b"],
        embeddings=[[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
        texts=["Product A spec sheet", "Product B spec sheet"],
        metadatas=[{"name": "A"}, {"name": "B"}],
    )

    assert store.count() == 2

    results = store.query([1.0, 0.0, 0.0], top_k=1)
    assert len(results) == 1
    assert results[0].id == "a"
    assert results[0].text == "Product A spec sheet"


def test_faiss_query_on_empty_store_returns_no_results(tmp_path: Path) -> None:
    store = FaissVectorStore(dimension=3, index_path=tmp_path / "index")
    assert store.query([1.0, 0.0, 0.0]) == []
