#!/usr/bin/env bash
set -euo pipefail

printf '%s\n' "Fintrust active application commands"
printf '%s\n' "Install: .venv/bin/python -m pip install -r requirements.txt"
printf '%s\n' "Run API: .venv/bin/uvicorn app.api.main:app --reload"
printf '%s\n' "Run tests: .venv/bin/pytest -v"
printf '%s\n' "Documentation: README.md"
printf '%s\n' "Legacy prototype: quarantined under legacy_archive/; do not run or import."