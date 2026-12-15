# AI SQL Assistant

Ask questions about a PostgreSQL database in plain English. The app uses LangChain + OpenAI to write SQL, runs it safely (read-only), and shows the results in a React + Bootstrap 5 UI.

Built step by step as a LangChain learning project.

| Step | Status |
|---|---|
| 1. FastAPI backend structure | ✅ done |
| 2. Configure PostgreSQL | ✅ done |
| 3. Sample employee/department tables | ✅ done |
| 4. LangChain ↔ PostgreSQL | ✅ done |
| 5. Natural language → SQL | ✅ done |
| 6. Safe SQL execution | ✅ done |
| 7. LangChain tools & agents | ✅ done |
| 8. React frontend | ✅ done |
| 9. Frontend ↔ backend | ✅ done |
| 10. Conversation history | ✅ done |
| 11. End-to-end testing | ⏳ |

## Backend setup

Requires Python 3.12+ (the macOS system Python 3.9 is too old).

```bash
cd backend
python3.12 -m venv .venv          # or: uv venv --python 3.12 .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # then fill in OPENAI_API_KEY and the two database URLs

# Create the database, sample tables and the read-only user (safe to re-run)
python -m scripts.setup_database

uvicorn app.main:app --reload --reload-dir app --port 8020
```

- Health check: http://localhost:8020/api/v1/health
- Interactive API docs: http://localhost:8020/docs

Run the tests:

```bash
pytest -q                                   # unit tests (no OpenAI calls)
python -m scripts.smoke_test                # end-to-end against the running server (uses OpenAI)
```

## How safety works

1. **SQL validator** (`app/utils/sql_validator.py`): parses every query with sqlglot (PostgreSQL dialect).
   It must be one read-only `SELECT`, use only approved tables, call no dangerous functions, and it gets a `LIMIT`.
2. **Read-only PostgreSQL role**: the app connects as `ai_sql_readonly`, which may only `SELECT` from
   `employees` and `departments`; every session is read-only with a 10 s statement timeout.
3. **Secrets** stay in `backend/.env` (git-ignored); the API only reports *whether* a key is configured.

## Frontend setup

Requires Node 20.19+.

```bash
cd frontend
npm install
npm run dev        # http://localhost:5191
```

The Vite dev server proxies `/api/*` to the backend on port 8020 (see `vite.config.js`),
so start the backend first. The request/response shapes the UI expects are documented
at the top of `src/services/api.js`.
