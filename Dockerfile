# The quote API (backend/) with the engine (engine/) inside. Data, keys and logins are never in the image: the
# engine's data (market copy, saved readings, photos), the backend's request log and the Google login are mounted
# at run time (docker-compose.yml).
FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim

ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PYTHONUNBUFFERED=1
WORKDIR /app/backend

# Libraries first (cached until a lock file changes), then the code
COPY engine/pyproject.toml engine/uv.lock engine/README.md /app/engine/
COPY backend/pyproject.toml backend/uv.lock /app/backend/
RUN uv sync --frozen --no-dev --no-install-local

COPY engine/src /app/engine/src
COPY engine/scripts /app/engine/scripts
COPY backend/app /app/backend/app
COPY backend/alembic.ini /app/backend/alembic.ini
COPY backend/migrations /app/backend/migrations
RUN uv sync --frozen --no-dev && rm -f /app/engine/scripts/bank_figures.py

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["/app/backend/.venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
