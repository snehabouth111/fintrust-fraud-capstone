# GEN-AI Case Study – Executive Summary Report

## Details of Submission
Participant: Sneha Bouth  
Case Study: AI-Powered Banking Fraud Investigation and Dispute Resolution  
Date: December 23, 2026  
Overall Score: 86 / 100 provisional; 86 / 95 excluding the blocked Devin Workflow category (90.5% of assessable points).  
Grade: Good (provisional numerical band)  
Status: Needs Rework

## Evaluation Summary Table

| Submission Complete (Yes/No) | Business Understanding | Architecture Quality | Agent Design Quality | Workflow & Orchestration | GenAI & Policy RAG | Explainability, Audit & Human Governance | API, Security & Testing | Devin Workflow | Implementation Readiness | Score (out of 100) | Key Remarks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| No | 9/10<br>Basis: The case framing addresses conflicting evidence, analyst preparation, policy guidance, and human control.<br>Gap: No measured efficiency target or detailed privacy impact analysis. | 13/15<br>Basis: FastAPI, portal, typed agents, two runtime adapters, tools, retrieval, and SQLite are separated into modules.<br>Gap: Runtime checkpoints/sessions are process-local, not durable across restarts or workers. | 13/15<br>Basis: Six named specialist stages produce typed outputs and use evidence tools/provenance.<br>Gap: No distinct risk/history specialist; customer history is limited to the fixture profile and notes. | 10/10<br>Basis: Both runtimes complete the same-case intake-to-review flow, pause/resume, and pass normalized parity tests.<br>Gap: Resumability is proven within one process, not across restarts or workers. | 13/15<br>Basis: Complaint extraction is schema-constrained with explicit fallback; v2.0 chunks return section citations and cosine scores with abstention.<br>Gap: Hashed vectors are not semantic model embeddings, and configured Anthropic execution was not tested. | 14/15<br>Basis: Human gates resume on analyst input; SQLite audit is append-only and links analyst, decision, rationale, time, and event ID.<br>Gap: Evidence provenance is report-level rather than recorded as immutable evidence events. | 10/10<br>Basis: Sensitive routes enforce authentication/role checks; all 17 tests pass, including 401/403 coverage, lifecycle, and runtime behavior.<br>Gap: The demonstrated Basic-auth setup is development-only; production identity/TLS remains deployment work. | 0/5<br>Basis: The blocker log records unavailable SSO identity-provider details; participant reports access blocked at `wipro.devinenterprise.com`.<br>Gap: No Devin assignment, reviewed Devin changes, or Devin-produced test evidence is present. | 4/5<br>Basis: The active application is runnable and its 17-test acceptance suite passes.<br>Gap: `requirements.txt` requests ADK 2.7+ and Anthropic 2.24+, while the tested `.venv` has ADK 1.40.0 and no Anthropic package. | 86/100 provisional; 86/95 excluding Devin | Official completeness gate: No. Per participant request, this supplemental score uses Workflow /10 and GenAI /15, reversed from the evaluator prompt's /15 and /10. Devin evidence remains absent, so official evaluation cannot proceed. |

The official completeness gate remains **not met**: the submission lacks the required Devin assignment, reviewed changes, and Devin-specific test evidence. The participant reports that Devin SSO access was blocked at `wipro.devinenterprise.com`; the repository's [docs/Devin_SSO_BLOCKER_LOG.md](docs/Devin_SSO_BLOCKER_LOG.md) documents missing identity-provider details and authorized credentials but contains no engineering-work evidence. No Devin activity or logs have been fabricated. The evaluator prompt directs the reviewer to stop detailed scoring when a major required component is missing. At the participant's explicit request, the table above is a **supplemental provisional score**, not a claim that the official completeness gate passed. Its requested Workflow and GenAI weights (10 and 15) differ from the prompt's base weights (15 and 10); all nine requested dimensions still sum to 100. The recalibration reflects complete tested demo workflows and endpoint security coverage; it does not waive the production-persistence or dependency-version gaps noted in the table.

## Final Recommendations for Participant

1. If access becomes available, provide authentic Devin workflow evidence: the task definition, scope and constraints, reviewed changes, and test results. The participant reports SSO access was blocked at `wipro.devinenterprise.com`; this is a blocker explanation, not evidence of Devin engineering activity.
2. Before production, replace development HTTP Basic authentication with the bank-approved OIDC/SAML integration, enforce TLS and claim-based authorization, and use managed secret storage. Current behavior and the production requirement are described in [README.md](README.md).
3. Persist runtime checkpoints/sessions in a durable shared store for multi-process or restart recovery; LangGraph currently uses `MemorySaver` and ADK uses `InMemorySessionService`.
4. Align `requirements.txt` with the tested environment or rebuild and test a clean environment from that file. Requirements request Google ADK 2.7+ and Anthropic 2.24+, while installed `.venv` metadata reports Google ADK 1.40.0 and no Anthropic package.
5. Evaluate hashed-vector retrieval against a policy relevance set and tune it or select an approved local embedding model if semantic quality is insufficient. Add an Anthropic integration test in an approved environment; current tests verify deterministic fallback, not a live Anthropic call.
6. Add a dedicated customer risk/history stage for disputed history and observed indicators if required by the official case-study specification; current customer context returns fixture profile status and note.

## Strengths to Highlight

- The LangGraph runtime has six explicit specialist nodes, checkpointed state, a human-review `interrupt()`, and a resume function in [app/runtimes/langgraph_runtime.py](app/runtimes/langgraph_runtime.py).
- The Google ADK runtime executes six specialist `BaseAgent`s and a request-input gate through `Runner.run_async` and `InMemorySessionService`; it returns the executed event-author trace in [app/runtimes/adk_runtime.py](app/runtimes/adk_runtime.py).
- Both runtimes return normalized Pydantic outputs with field-level provenance and evidence source IDs. The shared BFS-FRD-1001 tests compare normalized case, extraction, analysis, policy, evidence, and recommendation fields.
- Complaint extraction uses a constrained tool schema and Pydantic validation when Anthropic is configured; otherwise output is explicitly marked `deterministic_fallback`. Injection-like customer content remains untrusted evidence.
- Policy retrieval chunks the active v2.0 policy, ranks local hashed vectors by cosine similarity, returns document/version/section/chunk/score metadata, excludes superseded v1.0, and abstains for unsupported cases.
- SQLite persists complaint cases, status transitions, reports, analyst identity, decision, rationale, timestamp, and audit event linkage. Audit update/delete triggers protect append-only event history.
- Sensitive case, investigation, review, and audit routes require authentication and the analyst role. The archived prototype and its old guides are separated from the active runtime.
- [docs/pytest_output.txt](docs/pytest_output.txt) records 17 passing tests covering duplicate claims, policy citation/abstention, outages, ADK execution, LangGraph resume, cross-runtime parity, auth, and persisted review transitions.

## Areas for Improvement

- Devin workflow evidence remains absent and is the outstanding mandatory completeness gap. The participant reports SSO access was blocked at `wipro.devinenterprise.com`; [docs/Devin_SSO_BLOCKER_LOG.md](docs/Devin_SSO_BLOCKER_LOG.md) records identity integration prerequisites but contains no task, review, or Devin-produced tests.
- Runtime checkpoint/session persistence is process-local. A service restart or a different worker cannot resume a pending LangGraph/ADK investigation.
- Hashed feature vectors provide deterministic offline cosine retrieval but are not semantic pretrained embeddings. Relevance quality should be measured against a representative policy-query set.
- The tested `.venv` lacks the Anthropic SDK, so tests exercise deterministic fallback; configured model extraction is not integration-tested. Current `requirements.txt` also specifies newer Google ADK and Anthropic versions than are installed in the passing test environment.
- HTTP Basic and the single configured analyst role are development controls. Production SSO, per-user identity lifecycle, TLS termination, and managed secrets remain deployment work.
- `request_more_information` returns the case to `INVESTIGATING` and permits a fresh run, but there is no separate evidence-update endpoint or full analyst follow-up queue.

## Learning Outcomes Demonstrated

The implementation demonstrates typed multi-stage workflows, real LangGraph and Google ADK orchestration, checkpoint/session resumption, constrained model extraction with an explicit offline fallback, local vector retrieval and abstention, field-level provenance, SQLite-backed case/audit persistence, role-protected FastAPI routes, and cross-runtime parity testing. Devin-assisted engineering practice is not demonstrated because supporting evidence was not provided.

## Final Verdict on Solution Quality

The code submission has a substantially complete, human-governed investigation path for both frameworks, with protected APIs, persisted case review, traceable evidence, policy abstention, and 17 passing tests. The supplemental provisional score is **86/100** (or **86/95** excluding the blocked Devin category). Official status remains **Needs Rework** because the completeness gate is unmet by missing Devin engineering evidence; under the evaluator prompt, official evaluation cannot proceed to detailed scoring until that required component is addressed. The numeric table is included only because the participant explicitly requested a provisional score; no Devin evidence has been invented.