from unittest.mock import MagicMock, patch

from specsage.automation.summarizer import DigestSummarizer
from specsage.ingestion.loader import ProductRecord


def test_summarize_with_no_changes_short_circuits() -> None:
    with patch("specsage.automation.summarizer.ChatAnthropic") as mock_chat_anthropic:
        mock_llm = MagicMock()
        mock_chat_anthropic.return_value = mock_llm

        summarizer = DigestSummarizer(anthropic_api_key="test-key")
        result = summarizer.summarize([])

        assert "No knowledge base changes" in result
        mock_llm.invoke.assert_not_called()


def test_summarize_calls_llm_with_changed_records() -> None:
    with patch("specsage.automation.summarizer.ChatAnthropic") as mock_chat_anthropic:
        mock_llm = MagicMock()
        mock_llm.invoke.return_value = MagicMock(content="AeroFlow X1 added dry-run protection.")
        mock_chat_anthropic.return_value = mock_llm

        summarizer = DigestSummarizer(anthropic_api_key="test-key")
        record = ProductRecord(
            id="sp-101",
            name="AeroFlow X1 Inline Pump",
            category="Industrial Pumps",
            description="Firmware v2 adds dry-run protection.",
        )

        result = summarizer.summarize([record])

        assert result == "AeroFlow X1 added dry-run protection."
        mock_llm.invoke.assert_called_once()
