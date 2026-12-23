from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.core.schemas import CaseRecord, CaseReviewRecord, InvestigationReport


CASE_STATUSES = {
    "CREATED",
    "INVESTIGATING",
    "PENDING_HUMAN_REVIEW",
    "APPROVED_FOR_ROUTING",
    "REJECTED",
}

class AuditLog:
    """Append-only local audit log. Mutation triggers are enforced by SQLite."""

    def __init__(self, path: str | Path = "cache/audit.sqlite3") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS audit_events (
                    event_id TEXT PRIMARY KEY,
                    occurred_at TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )"""
            )
            connection.executescript(
                """
                CREATE TRIGGER IF NOT EXISTS audit_events_no_update
                BEFORE UPDATE ON audit_events
                BEGIN SELECT RAISE(ABORT, 'audit events are append-only'); END;
                CREATE TRIGGER IF NOT EXISTS audit_events_no_delete
                BEFORE DELETE ON audit_events
                BEGIN SELECT RAISE(ABORT, 'audit events are append-only'); END;
                """
            )

    def append(self, event_type: str, actor: str, payload: dict[str, Any]) -> str:
        event_id = str(uuid4())
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO audit_events VALUES (?, ?, ?, ?, ?)",
                (
                    event_id,
                    datetime.now(timezone.utc).isoformat(),
                    event_type,
                    actor,
                    json.dumps(payload, sort_keys=True, separators=(",", ":")),
                ),
            )
        return event_id

    def list_events(self, limit: int = 100) -> list[dict[str, Any]]:
        bounded_limit = max(1, min(limit, 500))
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM audit_events ORDER BY occurred_at, event_id LIMIT ?",
                (bounded_limit,),
            ).fetchall()
        return [
            {
                "event_id": row["event_id"],
                "occurred_at": row["occurred_at"],
                "event_type": row["event_type"],
                "actor": row["actor"],
                "payload": json.loads(row["payload_json"]),
            }
            for row in rows
        ]


class CaseStore:
    """SQLite-backed case lifecycle and paused-runtime metadata."""

    def __init__(self, path: str | Path = "cache/audit.sqlite3", seed_fixtures: bool = True) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()
        if seed_fixtures:
            self._seed_fixtures()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS cases (
                    case_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    record_json TEXT NOT NULL,
                    runtime TEXT,
                    report_json TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    analyst_id TEXT,
                    decision TEXT,
                    rationale TEXT,
                    reviewed_at TEXT,
                    audit_event_id TEXT
                )"""
            )

    def _seed_fixtures(self) -> None:
        fixture_path = Path(__file__).resolve().parents[1] / "data" / "cases.json"
        with fixture_path.open(encoding="utf-8") as source:
            records = json.load(source)
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            connection.executemany(
                "INSERT OR IGNORE INTO cases (case_id, status, record_json, created_at, updated_at) "
                "VALUES (?, 'CREATED', ?, ?, ?)",
                [
                    (record["case_id"], json.dumps(record, sort_keys=True), now, now)
                    for record in records
                ],
            )

    def _to_model(self, row: sqlite3.Row) -> CaseReviewRecord:
        report = InvestigationReport.model_validate(json.loads(row["report_json"])) if row["report_json"] else None
        return CaseReviewRecord(
            case_id=row["case_id"],
            status=row["status"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            record=CaseRecord.model_validate(json.loads(row["record_json"])),
            runtime=row["runtime"],
            report=report,
            analyst_id=row["analyst_id"],
            decision=row["decision"],
            rationale=row["rationale"],
            reviewed_at=row["reviewed_at"],
            audit_event_id=row["audit_event_id"],
        )

    def list_cases(self) -> list[CaseReviewRecord]:
        with self._connect() as connection:
            rows = connection.execute("SELECT * FROM cases ORDER BY created_at, case_id").fetchall()
        return [self._to_model(row) for row in rows]

    def get_case(self, case_id: str) -> CaseReviewRecord:
        with self._connect() as connection:
            row = connection.execute("SELECT * FROM cases WHERE case_id = ?", (case_id,)).fetchone()
        if row is None:
            raise KeyError(f"Unknown case: {case_id}")
        return self._to_model(row)

    def create_case(self, case: CaseRecord) -> CaseReviewRecord:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO cases (case_id, status, record_json, created_at, updated_at) VALUES (?, 'CREATED', ?, ?, ?)",
                (case.case_id, case.model_dump_json(), now, now),
            )
        return self.get_case(case.case_id)

    def set_audit_event(self, case_id: str, event_id: str) -> None:
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE cases SET audit_event_id = ?, updated_at = ? WHERE case_id = ?",
                (event_id, datetime.now(timezone.utc).isoformat(), case_id),
            )
            if not cursor.rowcount:
                raise KeyError(f"Unknown case: {case_id}")

    def begin_investigation(self, case_id: str) -> CaseReviewRecord:
        return self._transition(case_id, "INVESTIGATING")

    def finish_investigation(self, case_id: str, runtime: str, report: InvestigationReport) -> CaseReviewRecord:
        return self._transition(
            case_id,
            "PENDING_HUMAN_REVIEW",
            runtime=runtime,
            report_json=report.model_dump_json(),
        )

    def record_review(
        self,
        case_id: str,
        decision: str,
        analyst_id: str,
        rationale: str,
        event_id: str,
        report: InvestigationReport | None = None,
    ) -> CaseReviewRecord:
        status_by_decision = {
            "approve": "APPROVED_FOR_ROUTING",
            "reject": "REJECTED",
            "request_more_information": "INVESTIGATING",
        }
        if decision not in status_by_decision:
            raise ValueError("Unsupported analyst decision")
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            if decision == "request_more_information":
                cursor = connection.execute(
                    """UPDATE cases SET status = 'INVESTIGATING', runtime = NULL, report_json = NULL,
                       analyst_id = ?, decision = ?, rationale = ?, reviewed_at = ?,
                       audit_event_id = ?, updated_at = ? WHERE case_id = ? AND status = 'PENDING_HUMAN_REVIEW'""",
                    (analyst_id, decision, rationale, now, event_id, now, case_id),
                )
            else:
                cursor = connection.execute(
                    """UPDATE cases SET status = ?, analyst_id = ?, decision = ?, rationale = ?,
                       reviewed_at = ?, audit_event_id = ?, report_json = COALESCE(?, report_json), updated_at = ?
                       WHERE case_id = ? AND status = 'PENDING_HUMAN_REVIEW'""",
                    (
                        status_by_decision[decision], analyst_id, decision, rationale,
                        now, event_id, report.model_dump_json() if report else None, now, case_id,
                    ),
                )
            if not cursor.rowcount:
                raise ValueError("Case is not awaiting human review")
        return self.get_case(case_id)

    def _transition(
        self,
        case_id: str,
        status: str,
        runtime: str | None = None,
        report_json: str | None = None,
    ) -> CaseReviewRecord:
        if status not in CASE_STATUSES:
            raise ValueError("Unknown case status")
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            row = connection.execute("SELECT status FROM cases WHERE case_id = ?", (case_id,)).fetchone()
            if row is None:
                raise KeyError(f"Unknown case: {case_id}")
            current = row["status"]
            allowed = {
                "CREATED": {"INVESTIGATING"},
                "INVESTIGATING": {"INVESTIGATING", "PENDING_HUMAN_REVIEW", "CREATED"},
                "PENDING_HUMAN_REVIEW": {"INVESTIGATING"},
                "APPROVED_FOR_ROUTING": set(),
                "REJECTED": set(),
            }
            if status not in allowed[current]:
                raise ValueError(f"Invalid case transition: {current} -> {status}")
            connection.execute(
                """UPDATE cases SET status = ?, runtime = COALESCE(?, runtime),
                   report_json = COALESCE(?, report_json), updated_at = ? WHERE case_id = ?""",
                (status, runtime, report_json, now, case_id),
            )
        return self.get_case(case_id)
