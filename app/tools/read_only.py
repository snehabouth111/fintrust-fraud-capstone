from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from app.core.schemas import CaseRecord


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


class DataSourceUnavailable(RuntimeError):
    """Raised when a read-only source is unavailable; callers must not use a fallback."""


def _read_json(filename: str) -> list[dict[str, Any]]:
    if os.getenv("FINTRUST_DATA_OUTAGE", "").lower() in {"1", "true", "yes"}:
        raise DataSourceUnavailable("Read-only data source is unavailable")
    try:
        with (DATA_DIR / filename).open(encoding="utf-8") as source:
            records = json.load(source)
    except (OSError, json.JSONDecodeError) as error:
        raise DataSourceUnavailable(f"Could not read data source {filename}") from error
    if not isinstance(records, list):
        raise DataSourceUnavailable(f"Data source {filename} has an invalid shape")
    return records


def get_case_record(case_id: str) -> CaseRecord:
    """Read one case record. This tool never writes or updates a case."""
    for record in _read_json("cases.json"):
        if record.get("case_id") == case_id:
            return CaseRecord.model_validate(record)
    raise KeyError(f"Unknown case: {case_id}")


def get_transaction_record(transaction_id: str) -> dict[str, Any]:
    """Read one transaction record. This tool never changes transaction state."""
    for record in _read_json("transactions.json"):
        if record.get("transaction_id") == transaction_id:
            return record
    raise KeyError(f"Unknown transaction: {transaction_id}")


def get_customer_profile(customer_id: str) -> dict[str, Any]:
    """Read one customer profile. This tool never changes customer state."""
    for record in _read_json("customers.json"):
        if record.get("customer_id") == customer_id:
            return record
    raise KeyError(f"Unknown customer: {customer_id}")
