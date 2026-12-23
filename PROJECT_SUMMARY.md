# Project Summary

Fintrust is an analyst-governed dispute investigation demo with a FastAPI portal, SQLite-backed case lifecycle and append-only audit log, constrained complaint extraction with explicit fallback state, local vector policy retrieval, and independent LangGraph and Google ADK workflows.

Both runtimes produce typed evidence summaries and pause for analyst review. They do not execute refunds, account freezes, or fraud verdicts. The protected case, investigation, review, and audit endpoints require analyst authentication and role authorization.

See [README.md](README.md) for the current architecture and setup, [docs/comparison.md](docs/comparison.md) for runtime details, and [tests/test_capstone.py](tests/test_capstone.py) for acceptance coverage. Deprecated prototype material is quarantined in `legacy_archive/` and must not be run or imported.