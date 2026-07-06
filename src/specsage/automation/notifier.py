"""Delivery channel for the daily digest. Email (SMTP) is the default;
Slack is a one-line swap since both implement the same ``Notifier`` protocol
— easily configurable per the brief ("email, or another easily configurable
channel").
"""

from __future__ import annotations

import smtplib
from abc import ABC, abstractmethod
from email.message import EmailMessage

import httpx


class Notifier(ABC):
    @abstractmethod
    def send(self, subject: str, body: str) -> None: ...


class EmailNotifier(Notifier):
    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        username: str,
        password: str,
        from_address: str,
        recipients: list[str],
    ) -> None:
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.from_address = from_address
        self.recipients = recipients

    def send(self, subject: str, body: str) -> None:
        if not self.recipients:
            raise RuntimeError("No digest recipients configured (DIGEST_RECIPIENTS).")

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = self.from_address
        message["To"] = ", ".join(self.recipients)
        message.set_content(body)

        with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
            server.starttls()
            server.login(self.username, self.password)
            server.send_message(message)


class SlackNotifier(Notifier):
    def __init__(self, webhook_url: str) -> None:
        self.webhook_url = webhook_url

    def send(self, subject: str, body: str) -> None:
        if not self.webhook_url:
            raise RuntimeError("SLACK_WEBHOOK_URL is not configured.")
        payload = {"text": f"*{subject}*\n{body}"}
        response = httpx.post(self.webhook_url, json=payload, timeout=10)
        response.raise_for_status()


def build_notifier(channel: str, settings) -> Notifier:
    """Factory keyed off SETTINGS.notification_channel — swap channels via .env only."""
    if channel == "email":
        return EmailNotifier(
            smtp_host=settings.smtp_host,
            smtp_port=settings.smtp_port,
            username=settings.smtp_username,
            password=settings.smtp_password,
            from_address=settings.smtp_from_address,
            recipients=settings.digest_recipient_list,
        )
    if channel == "slack":
        return SlackNotifier(webhook_url=settings.slack_webhook_url)
    raise ValueError(f"Unknown notification channel: {channel!r}")
