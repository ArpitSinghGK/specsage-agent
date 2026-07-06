"""FastAPI entrypoint: serves the /chat endpoint the website widget calls,
plus the static widget assets for easy embedding.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from specsage.agent.chat_agent import ProductChatAgent
from specsage.api.schemas import ChatRequest, ChatResponse, SourceSpan
from specsage.config import get_settings
from specsage.ingestion.embedder import Embedder
from specsage.store import build_vector_store

settings = get_settings()
app = FastAPI(title="SpecSage Product Knowledge API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.api_cors_origins.split(",")],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

_embedder = Embedder(settings.embedding_model_name)
_vector_store = build_vector_store(
    settings.vector_store_backend,
    dimension=_embedder.dimension,
    index_path=settings.faiss_index_path,
    api_key=settings.pinecone_api_key,
    environment=settings.pinecone_environment,
    index_name=settings.pinecone_index_name,
)
_agent = ProductChatAgent(
    vector_store=_vector_store,
    embedder=_embedder,
    anthropic_api_key=settings.anthropic_api_key,
    model=settings.chat_model,
)

widget_dir = Path(__file__).resolve().parent.parent.parent.parent / "widget"
if widget_dir.exists():
    app.mount("/widget", StaticFiles(directory=str(widget_dir)), name="widget")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "indexed_documents": _vector_store.count()}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="question must not be empty")

    result = _agent.answer(question)
    return ChatResponse(
        answer=result.answer,
        sources=[SourceSpan(id=doc.id, score=doc.score) for doc in result.sources],
    )
