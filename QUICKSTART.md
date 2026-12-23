# Quick Start

See [README.md](README.md) for full setup and security details.

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/uvicorn app.api.main:app --reload
```

Open `http://127.0.0.1:8000/`. Configure analyst credentials through the process environment before using protected endpoints. Run the tests with `.venv/bin/pytest -v`.