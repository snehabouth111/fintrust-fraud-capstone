from __future__ import annotations

import hmac
import os
from datetime import datetime, timezone
from typing import Annotated, Any
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.core.audit import AuditLog, CaseStore
from app.core.schemas import (
    CaseRecord,
    CaseReviewRequest,
    CaseReviewRecord,
    ComplaintSubmission,
    InvestigationReport,
    InvestigationRequest,
)
from app.tools.rag import ACTIVE_POLICY_VERSION, retrieve_active_policy
from app.tools.read_only import (
    DataSourceUnavailable,
    get_customer_profile,
    get_transaction_record,
)
from app.ui.portal import portal_response


app = FastAPI(
    title="Fintrust Fraud Investigation and Dispute Resolution",
    version="1.1.0",
    docs_url="/and/docs",
    redoc_url=None,
)
security = HTTPBasic(auto_error=False)
database_path = os.getenv("FINTRUST_AUDIT_DB", "cache/audit.sqlite3")
audit_log = AuditLog(database_path)
case_store = CaseStore(database_path)


def analyst_credentials(
    credentials: Annotated[HTTPBasicCredentials | None, Depends(security)],
) -> str:
    username = os.getenv("FINTRUST_ANALYST_USERNAME")
    password = os.getenv("FINTRUST_ANALYST_PASSWORD")
    if (
        credentials is None
        or not username
        or not password
        or not hmac.compare_digest(credentials.username.encode(), username.encode())
        or not hmac.compare_digest(credentials.password.encode(), password.encode())
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Analyst authentication required",
            headers={"WWW-Authenticate": "Basic"},
        )
    if os.getenv("FINTRUST_ANALYST_ROLE", "").casefold() != "analyst":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Analyst role required")
    return credentials.username


def _raise_source_error(error: DataSourceUnavailable) -> None:
    raise HTTPException(status_code=503, detail=str(error)) from error


@app.get("/", include_in_schema=False)
@app.get("/portal", include_in_schema=False)
def portal():
    return portal_response()


@app.post("/cases", response_model=CaseReviewRecord, status_code=status.HTTP_201_CREATED)
def create_case(
    submission: ComplaintSubmission,
    analyst: Annotated[str, Depends(analyst_credentials)],
) -> CaseReviewRecord:
    try:
        transaction = get_transaction_record(submission.transaction_id)
        customer = get_customer_profile(submission.customer_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except DataSourceUnavailable as error:
        _raise_source_error(error)

    duplicate_of = None
    duplicate_claim = any(word in submission.claim.casefold() for word in ("duplicate", "same transaction"))
    if duplicate_claim:
        duplicate_of = next((
            record.record.case_id
            for record in case_store.list_cases()
            if record.record.customer_id == submission.customer_id
            and record.record.amount_inr == transaction["amount_inr"]
            and record.record.transaction_id != submission.transaction_id
        ), None)
    case = CaseRecord(
        case_id=f"FRD-{uuid4().hex[:12].upper()}",
        customer_id=submission.customer_id,
        transaction_id=submission.transaction_id,
        amount_inr=int(transaction["amount_inr"]),
        customer_city=customer.get("home_city", "Unknown"),
        transaction_city=transaction.get("city", "Unknown"),
        device_recognized="UNKNOWN" not in str(transaction.get("device_id", "")).upper(),
        authentication_confirmed=transaction.get("authentication_status") == "confirmed",
        claim=submission.claim,
        scenario="duplicate" if duplicate_of else "complaint",
        duplicate_of=duplicate_of,
    )
    try:
        created = case_store.create_case(case)
    except Exception as error:
        raise HTTPException(status_code=409, detail="Could not persist complaint case") from error
    event_id = audit_log.append("case_created", analyst, {"case_id": case.case_id})
    case_store.set_audit_event(case.case_id, event_id)
    return created


@app.get("/cases", response_model=list[CaseReviewRecord])
def list_cases(
    analyst: Annotated[str, Depends(analyst_credentials)],
) -> list[CaseReviewRecord]:
    return case_store.list_cases()


@app.get("/cases/{case_id}", response_model=CaseReviewRecord)
def get_case_status(
    case_id: str,
    analyst: Annotated[str, Depends(analyst_credentials)],
) -> CaseReviewRecord:
    try:
        return case_store.get_case(case_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/investigate", response_model=InvestigationReport)
def investigate(
    request: InvestigationRequest,
    analyst: Annotated[str, Depends(analyst_credentials)],
    runtime: Annotated[str, Query(pattern="^(langgraph|adk)$")] = "langgraph",
) -> InvestigationReport:
    try:
        case_entry = case_store.begin_investigation(request.case_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    started_event = audit_log.append(
        "investigation_started",
        analyst,
        {"case_id": request.case_id, "runtime": runtime},
    )
    case_store.set_audit_event(request.case_id, started_event)

    try:
        if runtime == "langgraph":
            from app.runtimes.langgraph_runtime import run_langgraph

            result = run_langgraph(request.case_id, case_entry.record)
        else:
            from app.runtimes.adk_runtime import run_adk

            result = run_adk(request.case_id, case_entry.record)
        pending = case_store.finish_investigation(request.case_id, runtime, result)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except DataSourceUnavailable as error:
        _raise_source_error(error)
    event_id = audit_log.append(
        "investigation_paused_for_review",
        "system",
        {"case_id": request.case_id, "runtime": runtime, "session_id": result.session_id},
    )
    case_store.set_audit_event(request.case_id, event_id)
    return pending.report or result


@app.post("/review")
def review_case(
    review: CaseReviewRequest,
    analyst: Annotated[str, Depends(analyst_credentials)],
) -> dict[str, Any]:
    try:
        case = case_store.get_case(review.case_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    if case.status != "PENDING_HUMAN_REVIEW" or case.report is None or case.report.session_id is None:
        raise HTTPException(status_code=409, detail="Case is not awaiting human review")

    try:
        if case.runtime == "langgraph":
            from app.runtimes.langgraph_runtime import resume_langgraph

            resume_langgraph(case.report.session_id, review.decision, analyst, review.note)
        elif case.runtime == "adk":
            from app.runtimes.adk_runtime import resume_adk

            resume_adk(case.report.session_id, review.decision, analyst, review.note)
        else:
            raise HTTPException(status_code=409, detail="No resumable runtime is recorded")
    except KeyError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except RuntimeError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

    reviewed_at = datetime.now(timezone.utc).isoformat()
    event_id = audit_log.append(
        "analyst_review_recorded",
        analyst,
        {
            "case_id": review.case_id,
            "decision": review.decision,
            "rationale": review.note,
            "reviewed_at": reviewed_at,
        },
    )
    reviewed_report = case.report.model_copy(update={"awaiting_analyst": False})
    try:
        reviewed = case_store.record_review(
            review.case_id,
            review.decision,
            analyst,
            review.note,
            event_id,
            reviewed_report,
        )
    except (KeyError, ValueError) as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return {
        "status": reviewed.status,
        "event_id": event_id,
        "analyst_id": reviewed.analyst_id,
        "decision": reviewed.decision,
        "rationale": reviewed.rationale,
        "reviewed_at": reviewed.reviewed_at,
        "message": "Analyst decision recorded; no refund, freeze, or fraud verdict was executed.",
    }


@app.get("/audit")
def get_audit(
    analyst: Annotated[str, Depends(analyst_credentials)],
    limit: int = Query(default=100, ge=1, le=500),
) -> list[dict[str, Any]]:
    return audit_log.list_events(limit)


@app.get("/policies/active")
def active_policy() -> dict[str, Any]:
    try:
        policy = retrieve_active_policy("unauthorized duplicate disputed transaction authentication")
    except DataSourceUnavailable as error:
        _raise_source_error(error)
    if policy is None or policy["version"] != ACTIVE_POLICY_VERSION:
        raise HTTPException(status_code=503, detail="Active v2.0 policy is unavailable")
    return policy