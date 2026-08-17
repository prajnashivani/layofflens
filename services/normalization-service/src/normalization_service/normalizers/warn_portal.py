"""Map WARN portal shape to canonical record."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any


def normalize_warn_portal(raw: dict[str, Any]) -> dict[str, Any]:
    return {
        "record_id": str(uuid.uuid4()),
        "employer_name": raw["employer_name"],
        "source": "warn_portal",
        "state": raw.get("state"),
        "employee_count": int(raw.get("employee_count", 0)),
        "effective_date": raw.get("effective_date"),
        "normalized_at": datetime.now(UTC).isoformat(),
    }
