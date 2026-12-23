# Runtime Comparison

| Concern | LangGraph | Google ADK |
|---|---|---|
| Entry point | `POST /investigate?runtime=langgraph` | `POST /investigate?runtime=adk` |
| Coordinator | Compiled `StateGraph` with six explicit specialist nodes | `SequentialAgent` coordinator with six specialist `BaseAgent` instances and a `RequestInputAgent` |
| Execution trace | Specialist node names are recorded in the normalized report | Agent authors emitted by `Runner.run_async` are recorded in the normalized report |
| Persistence while paused | `MemorySaver` checkpoint keyed by a unique session/thread ID | `InMemorySessionService` session keyed by a unique session ID |
| Human gate and resume | `interrupt()` pauses the graph; `/review` resumes it with `Command(resume=...)` | Request-input gate sets pending confirmation in ADK session state; `/review` executes an ADK confirmation continuation on the stored session |
| Evidence and analysis | Shared typed specialist operations; read-only fixture tools | Same typed specialist operations invoked as ADK agents; read-only fixture tools |
| Provenance | Field-level source IDs and values in normalized output | Same provenance contract, plus ADK event trace |
| Policy retrieval | Active v2.0 chunk retrieval using local hashed vectors and cosine similarity; abstains below threshold | Same retrieval and abstention contract |
| Final financial action | None; analyst decision changes persisted case status only | None; analyst decision changes persisted case status only |

The framework orchestration is distinct; the normalized specialist contracts and evidence readers are shared. Both use `app/agents.py` for deterministic, typed stage calculations. Anthropic complaint extraction is optional and its validated output indicates whether it used the model or deterministic fallback. Google ADK itself runs without a remote model call, so the ADK agent trace is locally reproducible.

## Case Lifecycle and Controls

- Complaint records and runtime metadata are stored in SQLite. The case moves through `CREATED`, `INVESTIGATING`, and `PENDING_HUMAN_REVIEW`; a recorded analyst decision can set `APPROVED_FOR_ROUTING` or `REJECTED`.
- `GET /cases`, `GET /cases/{case_id}`, `POST /investigate`, `GET /audit`, and `POST /review` require valid analyst Basic credentials and the analyst role. Complaint creation is also protected.
- The review endpoint resumes the paused runtime before recording the analyst identity, decision, rationale, timestamp, and audit event ID. No refund, freeze, or final fraud verdict is executed.
- The SQLite audit table blocks event updates and deletes. Data readers return service-unavailable errors rather than fabricated fallback data.
- Customer narratives are treated as untrusted evidence; extraction has no action tools and injection-like text cannot authorize decisions.
- `/and/docs` exposes the OpenAPI schema and `/` (also `/portal`) serves the HTML analyst workspace.

HTTP Basic is a local development control. Production requires the bank-approved OIDC/SAML provider and role mapping described in `README.md`; no Devin identity integration or Devin engineering activity is represented by this runtime comparison.
