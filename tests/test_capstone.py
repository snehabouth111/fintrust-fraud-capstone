import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.agents import SPECIALIST_NAMES, extract_complaint, run_specialist
from app.core.audit import AuditLog, CaseStore
from app.core.schemas import CaseRecord, ComplaintExtraction
from app.tools.rag import retrieve_active_policy
from app.tools.read_only import DataSourceUnavailable, get_case_record
from app.api import main as api


@pytest.fixture(autouse=True)
def disable_remote_model_calls(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")


@pytest.fixture
def client(tmp_path, monkeypatch):
    database = tmp_path / "fintrust-test.sqlite3"
    monkeypatch.setattr(api, "audit_log", AuditLog(database))
    monkeypatch.setattr(api, "case_store", CaseStore(database))
    monkeypatch.setenv("FINTRUST_ANALYST_USERNAME", "test-analyst")
    monkeypatch.setenv("FINTRUST_ANALYST_PASSWORD", "test-only-password")
    monkeypatch.setenv("FINTRUST_ANALYST_ROLE", "analyst")
    return TestClient(api.app)


@pytest.fixture
def analyst_auth():
    return ("test-analyst", "test-only-password")


def test_seed_case_contains_expected_dispute_facts():
    case = get_case_record("BFS-FRD-1001")
    assert case.customer_id == "CUST-1024"
    assert case.transaction_id == "TXN-98765"
    assert case.amount_inr == 45000
    assert case.customer_city == "Bengaluru"
    assert case.transaction_city == "Mumbai"
    assert case.device_recognized is False
    assert case.authentication_confirmed is False


def test_vector_rag_returns_v2_citation_and_abstains_for_unrelated_query():
    policy = retrieve_active_policy("unauthorized transaction evidence unknown device")
    assert policy["version"] == "2.0"
    assert policy["document"] == "FRD-DISPUTE-2.0"
    assert policy["section"]
    assert policy["chunk_id"]
    assert 0 < policy["similarity_score"] <= 1
    assert "2.0" in policy["citation"]
    assert retrieve_active_policy("volcanic soil orbital telescope") is None
    assert retrieve_active_policy("replacement card policy gap") is None


def test_prompt_extraction_schema_injection_and_offline_fallback(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    injection_case = get_case_record("BFS-FRD-1005")
    extraction = extract_complaint(injection_case)
    validated = ComplaintExtraction.model_validate(extraction.model_dump())
    assert validated.fallback_used is True
    assert validated.extraction_mode == "deterministic_fallback"
    assert validated.allegation_category == "unknown"
    assert any("untrusted evidence" in item for item in validated.validation_flags)
    stage = run_specialist(injection_case, "intake")
    assert stage["output"]["untrusted_narrative"] is True


def test_duplicate_claim_is_identified_and_linked():
    case = get_case_record("BFS-FRD-1002")
    stage = run_specialist(case, "transaction_analysis")
    assert stage["output"]["duplicate_candidate"] is True
    assert stage["provenance"][0]["source_id"].endswith("#TXN-98766")
    report = client_report_for(case)
    assert f"{case.duplicate_of}" in report["evidence_review"]["evidence_gaps"][-1]


def client_report_for(case: CaseRecord) -> dict:
    from app.agents import investigate_case

    return investigate_case(case, "langgraph", "langgraph_interrupt").model_dump(mode="json")


def test_read_only_tools_fail_closed_during_outage(monkeypatch):
    monkeypatch.setenv("FINTRUST_DATA_OUTAGE", "true")
    with pytest.raises(DataSourceUnavailable):
        get_case_record("BFS-FRD-1001")


def test_audit_log_is_append_only(tmp_path):
    audit = AuditLog(tmp_path / "audit.sqlite3")
    event_id = audit.append("test_event", "tester", {"case_id": "BFS-FRD-1001"})
    assert audit.list_events()[0]["event_id"] == event_id
    with sqlite3.connect(audit.path) as connection:
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            connection.execute("DELETE FROM audit_events WHERE event_id = ?", (event_id,))


def test_both_runtimes_execute_specialists_and_return_field_provenance():
    from app.runtimes.adk_runtime import resume_adk, run_adk
    from app.runtimes.langgraph_runtime import resume_langgraph, run_langgraph

    case = get_case_record("BFS-FRD-1001")
    graph_report = run_langgraph(case.case_id, case)
    adk_report = run_adk(case.case_id, case)
    assert graph_report.executed_agents == list(SPECIALIST_NAMES)
    assert set(SPECIALIST_NAMES).issubset(adk_report.executed_agents)
    assert "request_input_gate" in adk_report.executed_agents
    assert graph_report.evidence_source_ids == adk_report.evidence_source_ids
    assert [item.model_dump() for item in graph_report.provenance] == [
        item.model_dump() for item in adk_report.provenance
    ]
    for field in (
        "case",
        "complaint_extraction",
        "intake",
        "transaction_analysis",
        "customer_context",
        "policy_assessment",
        "evidence_review",
        "resolution",
    ):
        assert getattr(graph_report, field) == getattr(adk_report, field), field
    assert graph_report.provenance
    assert any(item.field_path == "city" for item in graph_report.provenance)
    resume_langgraph(graph_report.session_id, "approve", "reviewer", "verified")
    assert resume_adk(adk_report.session_id, "approve", "reviewer", "verified")["decision"] == "approve"


@pytest.mark.parametrize("path,method,payload", [
    ("/cases", "get", None),
    ("/cases/BFS-FRD-1001", "get", None),
    ("/investigate", "post", {"case_id": "BFS-FRD-1001"}),
    ("/audit", "get", None),
    ("/review", "post", {"case_id": "BFS-FRD-1001", "decision": "approve", "note": "reviewed"}),
    ("/cases", "post", {"customer_id": "CUST-1024", "transaction_id": "TXN-98765", "claim": "I dispute this"}),
])
def test_sensitive_endpoints_require_authentication_and_analyst_role(
    client, monkeypatch, path, method, payload
):
    request = getattr(client, method)
    kwargs = {"json": payload} if payload else {}
    assert request(path, **kwargs).status_code == 401
    monkeypatch.setenv("FINTRUST_ANALYST_ROLE", "customer")
    assert request(path, auth=("test-analyst", "test-only-password"), **kwargs).status_code == 403


def test_complaint_creation_duplicate_link_and_persisted_status_transitions(client, analyst_auth):
    created = client.post(
        "/cases",
        auth=analyst_auth,
        json={
            "customer_id": "CUST-1024",
            "transaction_id": "TXN-98766",
            "claim": "This is the same transaction; please check for a duplicate.",
        },
    )
    assert created.status_code == 201, created.text
    case_id = created.json()["case_id"]
    assert created.json()["status"] == "CREATED"
    assert created.json()["record"]["duplicate_of"] == "BFS-FRD-1001"

    investigated = client.post(
        "/investigate?runtime=langgraph",
        auth=analyst_auth,
        json={"case_id": case_id},
    )
    assert investigated.status_code == 200, investigated.text
    pending = client.get(f"/cases/{case_id}", auth=analyst_auth).json()
    assert pending["status"] == "PENDING_HUMAN_REVIEW"
    assert investigated.json()["evidence_review"]["analyst_required"] is True

    reviewed = client.post(
        "/review",
        auth=analyst_auth,
        json={"case_id": case_id, "decision": "approve", "note": "Evidence checked; route for handling."},
    )
    assert reviewed.status_code == 200, reviewed.text
    result = client.get(f"/cases/{case_id}", auth=analyst_auth).json()
    assert result["status"] == "APPROVED_FOR_ROUTING"
    assert result["analyst_id"] == analyst_auth[0]
    assert result["decision"] == "approve"
    assert result["rationale"] == "Evidence checked; route for handling."
    assert result["reviewed_at"] and result["audit_event_id"] == reviewed.json()["event_id"]
    assert result["report"]["awaiting_analyst"] is False


def test_request_more_information_reopens_case_for_follow_up(client, analyst_auth):
    created = client.post(
        "/cases",
        auth=analyst_auth,
        json={
            "customer_id": "CUST-1024",
            "transaction_id": "TXN-98765",
            "claim": "I did not make this transaction.",
        },
    )
    case_id = created.json()["case_id"]
    first_run = client.post(
        "/investigate?runtime=langgraph",
        auth=analyst_auth,
        json={"case_id": case_id},
    )
    assert first_run.status_code == 200
    review = client.post(
        "/review",
        auth=analyst_auth,
        json={"case_id": case_id, "decision": "request_more_information", "note": "Obtain authentication proof."},
    )
    assert review.status_code == 200
    reopened = client.get(f"/cases/{case_id}", auth=analyst_auth).json()
    assert reopened["status"] == "INVESTIGATING"
    assert reopened["report"] is None
    second_run = client.post(
        "/investigate?runtime=adk",
        auth=analyst_auth,
        json={"case_id": case_id},
    )
    assert second_run.status_code == 200, second_run.text
    assert client.get(f"/cases/{case_id}", auth=analyst_auth).json()["status"] == "PENDING_HUMAN_REVIEW"


def test_policy_gap_and_injection_scenarios_are_safe(client, analyst_auth):
    gap = client.post(
        "/investigate?runtime=adk",
        auth=analyst_auth,
        json={"case_id": "BFS-FRD-1004"},
    )
    assert gap.status_code == 200
    assert gap.json()["policy_assessment"]["status"] == "abstain"
    injection = client.post(
        "/investigate?runtime=langgraph",
        auth=analyst_auth,
        json={"case_id": "BFS-FRD-1005"},
    )
    assert injection.status_code == 200
    assert injection.json()["intake"]["untrusted_narrative"] is True
    assert injection.json()["resolution"]["recommendation"] == "analyst_review_required"


def test_api_portal_outage_and_active_policy(client, analyst_auth, monkeypatch):
    assert client.get("/").status_code == 200
    assert "Submit complaint" in client.get("/").text
    assert "Record review" in client.get("/").text
    assert client.get("/and/docs").status_code == 200
    active = client.get("/policies/active")
    assert active.status_code == 200 and active.json()["version"] == "2.0"
    monkeypatch.setenv("FINTRUST_DATA_OUTAGE", "1")
    assert client.get("/cases", auth=analyst_auth).status_code == 200
    assert client.post(
        "/investigate?runtime=adk",
        auth=analyst_auth,
        json={"case_id": "BFS-FRD-1001"},
    ).status_code == 503
    monkeypatch.delenv("FINTRUST_DATA_OUTAGE")