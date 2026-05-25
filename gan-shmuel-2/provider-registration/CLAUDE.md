# Provider Registration Service — CLAUDE.md

FastAPI service for supplier candidate registration and approval pipeline.

## Service Details
- **Port**: 5004
- **Database**: PostgreSQL 15, asyncpg driver (native async)
- **API Docs**: `/docs`
- **Metrics**: `/metrics` (Prometheus)

## Development Setup

```bash
# Install dependencies
uv sync --dev

# Run development server
uv run uvicorn src.main:app --reload --port 5004
```

## Core Business Logic

### Registration Flow
1. `POST /candidates` — Creates a `pending` candidate record in PostgreSQL
2. `GET /candidates` — Lists candidates with optional `status` / `product` filters and pagination
3. `POST /candidates/{id}/approve` — Calls billing service to create a provider, then marks candidate `approved`

### Approve Endpoint Behaviour
- Calls `POST /provider` on billing-service with `{"name": company_name}`
- If billing call fails for any reason (timeout, non-201, network error), returns HTTP 502 and candidate stays `pending`
- No silent degradation — consistency is enforced

### Known Edge Case: Partial Failure on Approve
If billing succeeds but the local UPDATE fails, candidate stays `pending`. On retry, billing will return 409 (duplicate name). Future improvement: query billing for existing provider by name before creating.

## asyncpg vs MySQL Connector

Unlike billing-service which uses `mysql-connector-python` wrapped in `run_in_executor()`, this service uses asyncpg natively:

- Pool created with `await asyncpg.create_pool(...)` in the FastAPI lifespan
- Query placeholders are `$1, $2, ...` (not `%s`)
- `conn.fetchrow()` returns `asyncpg.Record | None`
- `conn.fetch()` returns `list[asyncpg.Record]`
- JSONB: pass Python lists as `json.dumps(list)` with `$1::jsonb` in the query
- UUID: asyncpg handles `uuid.UUID` natively

## API Endpoints

| Method | Path | Status | Description |
|--------|------|--------|-------------|
| POST | `/candidates` | 201 | Register new supplier candidate |
| GET | `/candidates` | 200 | List candidates (filterable, paginated) |
| POST | `/candidates/{id}/approve` | 200 | Approve and register in billing service |
| GET | `/health` | 200 | Health check |
| GET | `/metrics` | 200 | Prometheus metrics |

## Docker

```bash
# Start only this service and its database
docker compose up -d registration-db provider-registration

# Start full stack
docker compose up -d
```

## Code Quality

```bash
uv run black src
uv run isort src
uv run flake8 src
uv run mypy src
```
