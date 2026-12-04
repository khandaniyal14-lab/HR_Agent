# Backend

Apply database changes before starting the API:

```powershell
uv run alembic upgrade head
```

Start the backend from this directory:

```powershell
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API processes elect one PostgreSQL-backed scheduler leader. Resume and
matching batches are limited to one record per run; Gmail ingestion is limited
to two messages per run. Scheduled jobs run every ten minutes with a single
instance per job. Local LLM calls are serialized.

Run the processing recovery and idempotency tests with:

```powershell
uv run python -m unittest discover -s tests -v
```