"""Email notification channel."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage
from typing import Any


def send_email_alert(
    smtp_host: str,
    smtp_port: int,
    from_addr: str,
    to_addr: str,
    signal: dict[str, Any],
) -> None:
    msg = EmailMessage()
    msg["Subject"] = f"LayoffLens alert: {signal.get('employer_name')}"
    msg["From"] = from_addr
    msg["To"] = to_addr
    msg.set_content(
        f"Confidence: {signal.get('confidence_score')}\n"
        f"Sources: {signal.get('sources')}"
    )
    with smtplib.SMTP(smtp_host, smtp_port) as smtp:
        smtp.send_message(msg)
