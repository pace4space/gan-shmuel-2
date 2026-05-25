# Multi-stage build for FastAPI provider registration service with uv
FROM python:3.13-slim AS builder

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

# Install dependencies (no lockfile required — resolved at build time)
COPY pyproject.toml ./
RUN uv sync --no-cache --no-dev

FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH"

COPY src/ ./src/

RUN useradd --create-home --shell /bin/bash appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 5004

HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; r=urllib.request.urlopen('http://localhost:5004/health'); exit(0 if __import__('json').loads(r.read()).get('status')=='healthy' else 1)"

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "5004"]
