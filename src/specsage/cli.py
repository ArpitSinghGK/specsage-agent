"""Command-line entrypoints: ingest the knowledge base, serve the API, or
run the digest automation once.

    python -m specsage.cli ingest
    python -m specsage.cli serve
    python -m specsage.cli digest
    python -m specsage.cli schedule
"""

from __future__ import annotations

import argparse
import logging

from specsage.automation.scheduler import run_daily_digest, run_scheduler
from specsage.config import get_settings
from specsage.ingestion.embedder import Embedder
from specsage.ingestion.loader import KnowledgeBaseLoader
from specsage.store import build_vector_store

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)


def ingest() -> None:
    """Load the knowledge base, embed every record, and upsert into the vector store."""
    settings = get_settings()
    loader = KnowledgeBaseLoader(settings.knowledge_base_path)
    embedder = Embedder(settings.embedding_model_name)
    vector_store = build_vector_store(
        settings.vector_store_backend,
        dimension=embedder.dimension,
        index_path=settings.faiss_index_path,
        api_key=settings.pinecone_api_key,
        environment=settings.pinecone_environment,
        index_name=settings.pinecone_index_name,
    )

    records = loader.load()
    texts = [record.to_document_text() for record in records]
    embeddings = embedder.embed_documents(texts)
    metadatas = [{"name": record.name, "category": record.category} for record in records]

    vector_store.upsert(
        ids=[record.id for record in records],
        embeddings=embeddings,
        texts=texts,
        metadatas=metadatas,
    )
    logger.info("Ingested %d product record(s) into the %s vector store.", len(records), settings.vector_store_backend)


def serve() -> None:
    import uvicorn

    uvicorn.run("specsage.api.main:app", host="0.0.0.0", port=8000, reload=False)


def digest() -> None:
    text = run_daily_digest()
    print(text)


def schedule() -> None:
    run_scheduler()


def main() -> None:
    parser = argparse.ArgumentParser(prog="specsage")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("ingest", help="Embed the knowledge base and populate the vector store.")
    subparsers.add_parser("serve", help="Run the FastAPI chat server.")
    subparsers.add_parser("digest", help="Run the monitor -> summarize -> notify pipeline once.")
    subparsers.add_parser("schedule", help="Run the digest pipeline on a daily cron schedule.")

    args = parser.parse_args()
    {"ingest": ingest, "serve": serve, "digest": digest, "schedule": schedule}[args.command]()


if __name__ == "__main__":
    main()
