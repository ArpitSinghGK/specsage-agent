"""Detects new or changed entries in the knowledge base since the last run.

State is a simple content-hash map persisted to disk. Swap this for a
database "last_synced_at" column or a CDC stream if the knowledge base
outgrows a flat file — the ``ChangeMonitor`` interface stays the same.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from specsage.ingestion.loader import KnowledgeBaseLoader, ProductRecord


class ChangeMonitor:
    def __init__(self, loader: KnowledgeBaseLoader, state_path: Path) -> None:
        self.loader = loader
        self.state_path = Path(state_path)
        self.state_path.parent.mkdir(parents=True, exist_ok=True)

    def detect_changes(self) -> list[ProductRecord]:
        """Return records that are new or whose content changed since the last check."""
        previous_hashes = self._load_state()
        current_records = self.loader.load()

        changed: list[ProductRecord] = []
        current_hashes: dict[str, str] = {}
        for record in current_records:
            digest = self._hash(record)
            current_hashes[record.id] = digest
            if previous_hashes.get(record.id) != digest:
                changed.append(record)

        self._save_state(current_hashes)
        return changed

    @staticmethod
    def _hash(record: ProductRecord) -> str:
        payload = json.dumps(
            {"name": record.name, "specs": record.specs, "description": record.description},
            sort_keys=True,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def _load_state(self) -> dict[str, str]:
        if not self.state_path.exists():
            return {}
        return json.loads(self.state_path.read_text(encoding="utf-8"))

    def _save_state(self, hashes: dict[str, str]) -> None:
        self.state_path.write_text(json.dumps(hashes, indent=2), encoding="utf-8")
