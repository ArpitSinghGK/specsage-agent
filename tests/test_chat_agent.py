from unittest.mock import MagicMock, patch

from specsage.agent.chat_agent import ProductChatAgent
from specsage.store.vector_store import ScoredDocument


class FakeEmbedder:
    dimension = 3

    def embed_query(self, text: str) -> list[float]:
        return [0.1, 0.2, 0.3]


class FakeVectorStore:
    def __init__(self, documents: list[ScoredDocument]) -> None:
        self._documents = documents

    def query(self, embedding, top_k=4):
        return self._documents[:top_k]


@patch("specsage.agent.chat_agent.ChatAnthropic")
def test_answer_uses_only_retrieved_context(mock_chat_anthropic) -> None:
    mock_llm = MagicMock()
    mock_llm.invoke.return_value = MagicMock(content="The AeroFlow X1 has a flow rate of 450 L/min.")
    mock_chat_anthropic.return_value = mock_llm

    documents = [ScoredDocument(id="sp-100", text="AeroFlow X1: flow_rate 450 L/min", metadata={}, score=0.9)]
    agent = ProductChatAgent(
        vector_store=FakeVectorStore(documents),
        embedder=FakeEmbedder(),
        anthropic_api_key="test-key",
    )

    result = agent.answer("What is the flow rate of the AeroFlow X1?")

    assert "450 L/min" in result.answer
    assert result.sources == documents
    mock_llm.invoke.assert_called_once()


@patch("specsage.agent.chat_agent.ChatAnthropic")
def test_answer_with_no_matching_context_short_circuits(mock_chat_anthropic) -> None:
    mock_llm = MagicMock()
    mock_chat_anthropic.return_value = mock_llm

    agent = ProductChatAgent(
        vector_store=FakeVectorStore([]),
        embedder=FakeEmbedder(),
        anthropic_api_key="test-key",
    )

    result = agent.answer("What is the meaning of life?")

    assert result.sources == []
    mock_llm.invoke.assert_not_called()
