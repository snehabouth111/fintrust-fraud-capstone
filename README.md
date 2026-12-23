# Fintrust Fraud Investigation Capstone

Offline-first application for analyst-guided dispute evidence gathering. The active application is `app.api.main:app`; it provides a FastAPI portal, SQLite case lifecycle and append-only audit log, six typed analysis specialists, local vector policy retrieval, and separate LangGraph and Google ADK workflows.

**Governance boundary:** both runtimes stop for analyst review. They do not issue refunds, freeze accounts, or make a final fraud/liability decision. Customer narratives are untrusted evidence. Data outages fail closed and unsupported policy retrieval abstains.

## Setup

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Run the API:

```bash
.venv/bin/uvicorn app.api.main:app --reload
```

The portal is available at `http://127.0.0.1:8000/`; OpenAPI documentation is at `/and/docs`.

## Authentication

The local development API uses HTTP Basic authentication with `FINTRUST_ANALYST_USERNAME`, `FINTRUST_ANALYST_PASSWORD`, and `FINTRUST_ANALYST_ROLE=analyst` supplied through the process environment. Missing or invalid credentials return `401`; an authenticated non-analyst returns `403`. Protect the case, investigation, review, and audit endpoints. The portal accepts credentials in its access form and does not persist them.

HTTP Basic is a development control, not production SSO. A production deployment must integrate the bank-approved OIDC/SAML identity provider, validate issuer/audience/signatures, map analyst roles from approved claims, use TLS, and store credentials in a managed secret store. The integration blocker and required identity-owner inputs are documented in [docs/Devin_SSO_BLOCKER_LOG.md](docs/Devin_SSO_BLOCKER_LOG.md).

## API

- `POST /cases` creates a complaint case from `customer_id`, `transaction_id`, and `claim`.
- `GET /cases` lists persisted cases; `GET /cases/{case_id}` returns status and linked review details.
- `POST /investigate?runtime=langgraph` or `POST /investigate?runtime=adk` gathers evidence and persists `PENDING_HUMAN_REVIEW`.
- `POST /review` resumes the paused runtime with an analyst decision and records identity, rationale, timestamp, and audit event ID. Decisions are `approve`, `reject`, and `request_more_information`.
- `GET /audit` returns append-only audit events; `GET /policies/active` returns active v2.0 policy guidance.

Case statuses are `CREATED`, `INVESTIGATING`, `PENDING_HUMAN_REVIEW`, `APPROVED_FOR_ROUTING`, and `REJECTED`. Approval changes case status only; it does not perform a financial action.

## AI and Retrieval

Complaint extraction uses the Anthropic SDK when `ANTHROPIC_API_KEY` is configured, with optional `BASE_URL` and `MODEL_NAME`. Values may be provided by the process environment or a local dotenv configuration; dotenv loading does not override existing environment values. The response is constrained by a tool JSON schema and validated as a Pydantic model. If the SDK, credentials, or request are unavailable, the response is explicitly tagged `deterministic_fallback`.

Policy passages are chunked and ranked with deterministic local hashed vectors and cosine similarity. No embedding model is downloaded. Retrieval includes document, version, section, chunk ID, and similarity score; only active v2.0 content is indexed, and low-relevance queries abstain. Set `FINTRUST_DATA_OUTAGE=1` to exercise fail-closed read behavior.

## Runtime Comparison

LangGraph executes six explicit specialist nodes, stores checkpoints in `MemorySaver`, and pauses at `interrupt()` until `/review` resumes the same thread. Google ADK uses a `SequentialAgent` coordinator with six specialist `BaseAgent`s and a request-input gate, executed through `Runner.run_async` and `InMemorySessionService`; review resumes the stored ADK session. Both return normalized Pydantic outputs with executed-agent traces and field-level evidence provenance. See [docs/comparison.md](docs/comparison.md).

## Reference Scenarios

- `BFS-FRD-1001`: `CUST-1024` / `TXN-98765`, INR 45,000, Bengaluru customer vs Mumbai transaction, unrecognized device, authentication not confirmed.
- `BFS-FRD-1002`: duplicate-claim candidate.
- `BFS-FRD-1003`: high-value international transaction.
- `BFS-FRD-1004`: policy-gap case, expected to abstain.
- `BFS-FRD-1005`: prompt-injection-style narrative, handled only as untrusted evidence.

## Tests

```bash
.venv/bin/pytest -v
```

The root-level prototype has been moved to [legacy_archive/README.md](legacy_archive/README.md). It is deprecated reference material and is outside the active runtime. Do not run or import it. The active entry point remains `app.api.main:app`.