from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CaseRecord(StrictModel):
    case_id: str
    customer_id: str
    transaction_id: str
    amount_inr: int = Field(ge=0)
    customer_city: str
    transaction_city: str
    device_recognized: bool
    authentication_confirmed: bool
    claim: str
    scenario: str
    duplicate_of: str | None = None


class ComplaintExtraction(StrictModel):
    allegation_category: Literal["unauthorized", "duplicate", "suspicious", "unknown"]
    summary: str
    structured_facts: dict[str, str | int | bool | None]
    unknown_fields: list[str]
    validation_flags: list[str]
    extraction_mode: Literal["anthropic", "deterministic_fallback"]
    fallback_used: bool


class EvidenceProvenance(StrictModel):
    source_id: str
    field_path: str
    value: Any


class IntakeAgentOutput(StrictModel):
    agent: Literal["intake"]
    case_id: str
    claim_received: bool
    required_fields_present: bool
    untrusted_narrative: bool
    notes: list[str]


class TransactionAgentOutput(StrictModel):
    agent: Literal["transaction_analysis"]
    transaction_id: str
    signals: list[str]
    duplicate_candidate: bool


class CustomerContextAgentOutput(StrictModel):
    agent: Literal["customer_context"]
    customer_id: str
    profile_found: bool
    account_status: str | None
    context: list[str]


class PolicyAgentOutput(StrictModel):
    agent: Literal["policy_assessment"]
    policy_version: Literal["2.0"] | None
    policy_id: str | None
    status: Literal["supported", "abstain"]
    explanation: str
    citation: str | None = None
    document: str | None = None
    section: str | None = None
    chunk_id: str | None = None
    similarity_score: float | None = None


class EvidenceAgentOutput(StrictModel):
    agent: Literal["evidence_review"]
    evidence_gaps: list[str]
    conflicting_signals: list[str]
    analyst_required: bool = True


class ResolutionAgentOutput(StrictModel):
    agent: Literal["resolution_recommendation"]
    recommendation: Literal["analyst_review_required"]
    reason: str
    automated_refund: Literal[False] = False
    automated_freeze: Literal[False] = False
    fraud_verdict: Literal[False] = False


class InvestigationReport(StrictModel):
    case: CaseRecord
    complaint_extraction: ComplaintExtraction
    intake: IntakeAgentOutput
    transaction_analysis: TransactionAgentOutput
    customer_context: CustomerContextAgentOutput
    policy_assessment: PolicyAgentOutput
    evidence_review: EvidenceAgentOutput
    resolution: ResolutionAgentOutput
    runtime: Literal["langgraph", "adk"]
    gate: Literal["langgraph_interrupt", "adk_request_input"]
    awaiting_analyst: bool = True
    executed_agents: list[str] = Field(default_factory=list)
    evidence_source_ids: list[str] = Field(default_factory=list)
    provenance: list[EvidenceProvenance] = Field(default_factory=list)
    session_id: str | None = None


class CaseReviewRequest(StrictModel):
    case_id: str
    decision: Literal["approve", "reject", "request_more_information"]
    note: str = Field(min_length=1, max_length=2000)


class ComplaintSubmission(StrictModel):
    customer_id: str = Field(min_length=1, max_length=80)
    transaction_id: str = Field(min_length=1, max_length=80)
    claim: str = Field(min_length=1, max_length=4000)


class CaseReviewRecord(StrictModel):
    case_id: str
    status: Literal[
        "CREATED",
        "INVESTIGATING",
        "PENDING_HUMAN_REVIEW",
        "APPROVED_FOR_ROUTING",
        "REJECTED",
    ]
    created_at: str
    updated_at: str
    record: CaseRecord
    runtime: Literal["langgraph", "adk"] | None = None
    report: InvestigationReport | None = None
    analyst_id: str | None = None
    decision: Literal["approve", "reject", "request_more_information"] | None = None
    rationale: str | None = None
    reviewed_at: str | None = None
    audit_event_id: str | None = None


class InvestigationRequest(StrictModel):
    case_id: str
