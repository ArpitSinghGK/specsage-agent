"""Turns a batch of new/changed knowledge-base entries into a short digest,
via Claude Sonnet (better suited to synthesis across many records than the
Haiku model used for single-question chat answers).
"""

from __future__ import annotations

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from specsage.ingestion.loader import ProductRecord

DIGEST_SYSTEM_PROMPT = """You write short internal/customer-facing digests summarizing recent
changes to a product knowledge base. Be factual and specific — reference product names and
what changed (new spec, updated spec, new product). Group related items. Keep it under
200 words. Do not add marketing language.
"""


class DigestSummarizer:
    def __init__(self, anthropic_api_key: str, model: str = "claude-sonnet-5") -> None:
        self.llm = ChatAnthropic(model=model, api_key=anthropic_api_key, max_tokens=600)

    def summarize(self, changed_records: list[ProductRecord]) -> str:
        if not changed_records:
            return "No knowledge base changes since the last digest."

        entries = "\n\n".join(
            f"- {record.name} ({record.category}): {record.description}" for record in changed_records
        )
        messages = [
            SystemMessage(content=DIGEST_SYSTEM_PROMPT),
            HumanMessage(content=f"New or changed entries today:\n\n{entries}"),
        ]
        response = self.llm.invoke(messages)
        return response.content
