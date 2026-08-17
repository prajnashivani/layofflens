#!/usr/bin/env python3
"""Validate OpenAPI spec and event JSON schemas."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "shared" / "contracts"


def validate_openapi() -> None:
    openapi_path = CONTRACTS / "openapi.yaml"
    if not openapi_path.exists():
        raise FileNotFoundError(f"Missing {openapi_path}")

    try:
        import yaml  # type: ignore[import-untyped]
    except ImportError:
        print("WARN: PyYAML not installed; skipping OpenAPI parse check")
        return

    with openapi_path.open() as f:
        spec = yaml.safe_load(f)

    assert spec.get("openapi", "").startswith("3."), "Expected OpenAPI 3.x"
    assert "paths" in spec, "OpenAPI spec must define paths"
    print(f"OK: {openapi_path.name}")


def validate_event_schemas() -> None:
    events_dir = CONTRACTS / "events"
    if not events_dir.exists():
        raise FileNotFoundError(f"Missing {events_dir}")

    schemas = list(events_dir.glob("*.json"))
    assert schemas, "No event schemas found"

    for path in schemas:
        with path.open() as f:
            schema = json.load(f)
        assert "$schema" in schema or "type" in schema, f"Invalid schema: {path.name}"
        print(f"OK: events/{path.name}")


def main() -> int:
    try:
        validate_openapi()
        validate_event_schemas()
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print("All contracts valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
