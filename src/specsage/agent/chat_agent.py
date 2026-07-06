"""RAG chat agent: retrieves product facts, then asks Claude Haiku to answer
strictly from that context. LangChain owns prompt orchestration + the LLM
call; our own VectorStore connector owns retrieval.
"""

from __future__ import annotations

from dataclasses import dataclass

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from specsage.agent.prompts import SYSTEM_PROMPT
from specsage.ingestion.embedder import Embedder
from specsage.store.vector_store import ScoredDocument, VectorStore


@dataclass
class ChatAnswer:
    answer: str
    sources: list[ScoredDocument]


class ProductChatAgent:
    """Answers visitor questions from the product knowledge base only."""

    def __init__(
        self,
        vector_store: VectorStore,
        embedder: Embedder,
        anthropic_api_key: str,
        model: str = "claude-haiku-4-5",
        top_k: int = 4,
    ) -> None:
        self.vector_store = vector_store
        self.embedder = embedder
        self.top_k = top_k
        self.llm = ChatAnthropic(model=model, api_key=anthropic_api_key, max_tokens=512)

    def answer(self, question: str) -> ChatAnswer:
        query_embedding = self.embedder.embed_query(question)
        sources = self.vector_store.query(query_embedding, top_k=self.top_k)

        if not sources:
            return ChatAnswer(
                answer="I don't have any product information matching that question yet.",
                sources=[],
            )

        context = "\n\n---\n\n".join(doc.text for doc in sources)
        messages = [
            SystemMessage(content=SYSTEM_PROMPT.format(context=context)),
            HumanMessage(content=question),
        ]
        response = self.llm.invoke(messages)
        return ChatAnswer(answer=response.content, sources=sources)
