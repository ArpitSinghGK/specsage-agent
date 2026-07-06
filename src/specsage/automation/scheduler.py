"""Runs the monitor -> summarizer -> notifier pipeline on a daily cadence.

Run once via `python -m specsage.cli digest`, or leave `run_scheduler()`
running as a lightweight always-on process (systemd unit / container).
"""

from __future__ import annotations

import logging

from apscheduler.schedulers.blocking import BlockingScheduler

from specsage.automation.monitor import ChangeMonitor
from specsage.automation.notifier import build_notifier
from specsage.automation.summarizer import DigestSummarizer
from specsage.config import get_settings
from specsage.ingestion.loader import KnowledgeBaseLoader

logger = logging.getLogger(__name__)


def run_daily_digest() -> str:
    """One end-to-end run: detect changes, summarize, notify. Returns the digest text."""
    settings = get_settings()

    loader = KnowledgeBaseLoader(settings.knowledge_base_path)
    monitor = ChangeMonitor(loader, settings.digest_state_path)
    summarizer = DigestSummarizer(settings.anthropic_api_key, model=settings.digest_model)
    notifier = build_notifier(settings.notification_channel, settings)

    changed_records = monitor.detect_changes()
    digest_text = summarizer.summarize(changed_records)

    if changed_records:
        notifier.send(subject="SpecSage: Daily Product Knowledge Digest", body=digest_text)
        logger.info("Sent digest covering %d changed record(s).", len(changed_records))
    else:
        logger.info("No changes detected — digest not sent.")

    return digest_text


def run_scheduler(hour: int = 8, minute: int = 0) -> None:
    """Blocking scheduler that fires `run_daily_digest` once a day at HH:MM (server time)."""
    scheduler = BlockingScheduler()
    scheduler.add_job(run_daily_digest, "cron", hour=hour, minute=minute, id="daily_digest")
    logger.info("Scheduler started — daily digest runs at %02d:%02d.", hour, minute)
    scheduler.start()
