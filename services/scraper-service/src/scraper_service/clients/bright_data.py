"""Bright Data Scraper Studio API client."""

from __future__ import annotations

from typing import Any

import httpx


class BrightDataClient:
    """Thin HTTP client — the only place that touches the external API."""

    def __init__(self, api_key: str, base_url: str = "https://api.brightdata.com") -> None:
        self._api_key = api_key
        self._base_url = base_url

    def run_collector(self, collector_id: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                f"{self._base_url}/dca/trigger",
                headers={"Authorization": f"Bearer {self._api_key}"},
                json={"collector_id": collector_id, "params": params or {}},
            )
            response.raise_for_status()
            return response.json()

    def self_heal(self, collector_id: str, run_id: str) -> dict[str, Any]:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                f"{self._base_url}/dca/self_heal",
                headers={"Authorization": f"Bearer {self._api_key}"},
                json={"collector_id": collector_id, "run_id": run_id},
            )
            response.raise_for_status()
            return response.json()
