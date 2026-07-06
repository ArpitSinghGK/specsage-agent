"""Loads structured product records from the knowledge base source.

The knowledge base is assumed to already be structured (per the brief) —
this module normalizes it into ``ProductRecord`` objects that the rest of
the pipeline (embedder, vector store, chat agent, digest monitor) can share.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ProductRecord:
    """One product / spec-sheet entry from the knowledge base."""

    id: str
    name: str
    category: str
    specs: dict[str, Any] = field(default_factory=dict)
    description: str = ""
    updated_at: str = ""

    def to_document_text(self) -> str:
        """Flatten the record into the text that gets embedded and retrieved."""
        spec_lines = "\n".join(f"- {key}: {value}" for key, value in self.specs.items())
        return (
            f"Product: {self.name}\n"
            f"Category: {self.category}\n"
            f"Description: {self.description}\n"
            f"Specifications:\n{spec_lines}"
        )


class KnowledgeBaseLoader:
    """Reads the structured data source (JSON today; swap in a DB/CSV client as needed)."""

    def __init__(self, source_path: Path) -> None:
        self.source_path = source_path

    def load(self) -> list[ProductRecord]:
        raw = json.loads(self.source_path.read_text(encoding="utf-8"))
        return [
            ProductRecord(
                id=str(item["id"]),
                name=item["name"],
                category=item.get("category", "uncategorized"),
                specs=item.get("specs", {}),
                description=item.get("description", ""),
                updated_at=item.get("updated_at", ""),
            )
            for item in raw
        ]
