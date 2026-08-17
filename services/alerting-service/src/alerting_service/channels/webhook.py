"""Webhook notification channel."""

from __future__ import annotations

from typing import Any

import httpx


def send_webhook_alert(url: str, signal: dict[str, Any]) -> None:
    with httpx.Client(timeout=10.0) as client:
        response = client.post(url, json=signal)
        response.raise_for_status()
