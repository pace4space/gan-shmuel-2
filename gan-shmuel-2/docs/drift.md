# Docs Drift — What the existing documentation got wrong or missed

This is the first-PR audit. Everything below is a discrepancy between what the docs claim and what the code actually does. Items are grouped by service. Fix these before pointing new teammates at the docs.

---

## weight-service

### Wrong endpoint names

| Documented | Actual |
|-----------|--------|
| `POST /batch` | `POST /batch-weight` |
| `GET /query` | Does not exist |

The path `/query` is referenced in CLAUDE.md but no such route is registered anywhere in the codebase.

### Undocumented endpoints (implemented but not mentioned)

- `GET /item/{item_id}` — fetch a single transaction by ID
- `GET /session/{session_id}` — fetch a full session (IN + OUT pair) by session UUID
- `GET /unknown` — list all containers that have no registered tare weight

### Wrong weight formula

CLAUDE.md states:
```
Bruto = Neto + Truck Tara + Σ(Container Tara)
```

The code in `src/utils/calculations.py` computes:
```
neto = bruto_in - bruto_out
truck_tara = bruto_out - container_tara_sum
```

Neto is calculated independently of container tara. The documented formula implies a different model. (There is also a second implementation in `SessionRepository._create_out_transaction` that uses a third formula — see Known Weirdness in ONBOARDING.md.)

### No environment variables documented

The following env vars are read from the environment (via `config.py` / pydantic-settings) but are not mentioned anywhere in CLAUDE.md or README.md:

- `DATABASE_URL`
- `DATABASE_POOL_SIZE`
- `DATABASE_MAX_OVERFLOW`
- `DATABASE_POOL_TIMEOUT`
- `UPLOAD_DIR`
- `HOST`
- `PORT`
- `DEBUG`
- `CORS_ORIGINS`
- `CORS_CREDENTIALS`
- `CORS_METHODS`
- `CORS_HEADERS`

### Undocumented batch-weight behaviour

CLAUDE.md says "Batch upload via CSV/JSON files in `/in` directory" but doesn't say that the client must pass the filename in the POST body as `{"file": "containers.csv"}`. A caller reading only the docs would not know how to use the endpoint.

### Undocumented CSV unit heuristic

The CSV parser silently auto-detects units: if a weight value exceeds 500 it is treated as lbs and converted to kg. There is no warning, no log, and no way to override. A 501 kg container is stored as ~227 kg.

---

## billing-service

### Singular/plural route mismatches

| Documented | Actual |
|-----------|--------|
| `GET /bills` | `GET /bill/{provider_id}` |
| `POST /trucks`, `PUT /trucks/{id}`, `GET /trucks/{id}` | `POST /truck`, `PUT /truck/{truck_id}`, `GET /truck/{truck_id}` |
| `POST /providers`, `PUT /providers/{id}` | `POST /provider`, `PUT /provider/{provider_id}` |

In every case the docs use the plural form; the actual routes use the singular. Hitting the documented paths returns 404.

### Missing list endpoint

There is no `GET /providers` or `GET /provider` that returns all providers. The docs don't mention this gap.

### "Exponential backoff" claim is inaccurate

CLAUDE.md and billing-service CLAUDE.md state: "Exponential backoff for Weight service calls."

The retry loop only sleeps on `httpx.TimeoutException` and generic `Exception`. Non-200, non-404 HTTP responses from the weight service are logged as warnings and immediately loop to the next attempt with no sleep. Retries for error responses are exhausted instantly.

### No environment variables documented

The following env vars are required but not documented anywhere:

- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `WEIGHT_SERVICE_URL`
- `WEIGHT_SERVICE_TIMEOUT`
- `WEIGHT_SERVICE_RETRIES`
- `UPLOAD_DIRECTORY`

### Dead code not mentioned in docs

- **`WeightTransaction` dataclass** (`models/database.py`) — defined but never used; the service works with raw `dict` objects.
- **`dependencies.py` (`get_database`)** — FastAPI dependency never imported or used; all DB calls go through `execute_query` directly.
- **`validate_timestamp_format`** (`datetime_utils.py`) — defined but never called; timestamps are passed through to the weight service unvalidated.
- **`record_request_metrics`** (`metrics.py`) — defined but never called; `REQUEST_COUNT` is always 0.

---

## shift-service

### Architecture section references files that do not exist

CLAUDE.md lists:
- `src/models/repositories.py` — **does not exist**. There is no repository layer; all database access is inline in the router functions.
- `src/models/schemas.py` — **does not exist**. The actual Pydantic schema file is `src/schemas.py` (top-level under `src/`).

### Role-based access is documented but not implemented

CLAUDE.md states: "Role-based access with weigher, supervisor, and admin permissions."

No router performs any role check. Any unauthenticated caller can create, update, or deactivate any operator, and start or end any shift.

### "Comprehensive handoff reports" is partially a TODO

CLAUDE.md describes "Comprehensive reports for seamless operator transitions." The `pending_issues` field in the handoff report is always an empty list. The code contains a `# TODO: Implement issue tracking` comment at the point where issues would be populated.

### `ActiveSession.started` is always the string `"recent"`

The handoff report's active sessions list includes a `started` field typed as `str`. It is always hardcoded to `"recent"` — not a real timestamp. This is a known gap (the weight service does not return session start timestamps) but it is not surfaced in the docs or the API schema.

### Dead and dangling configuration

- **`billing_service_url`** — present in `config.py` and stored in `MetricsService`, but no code ever calls the billing service.
- **`secret_key`** — present in `config.py` with default `"your-secret-key-change-in-production"`, but no code uses it for JWT signing or session management.

### No environment variables documented

The following env vars are read but not documented:

- `DATABASE_URL`
- `REDIS_URL`
- `WEIGHT_SERVICE_URL`
- `BILLING_SERVICE_URL`
- `SECRET_KEY`

### `record_request_metrics` defined but never called

Same pattern as billing-service: `metrics.py` defines and exports `record_request_metrics` but nothing calls it. `REQUEST_COUNT` is always 0.

---

## Cross-service (all three services)

### `/metrics` endpoint is broken in all three services

`get_metrics()` in each service constructs and returns a `PlainTextResponse` object. The FastAPI route handler also declares `response_class=PlainTextResponse`. FastAPI wraps the returned object in a second `PlainTextResponse`, producing the object's `__repr__` as the response body instead of actual Prometheus metrics text. Prometheus scraping will fail for all three services.

### `REQUEST_COUNT` Prometheus counter is always 0

`record_request_metrics()` is defined in all three `metrics.py` files and exported, but it is never called by any router or middleware. The counter never increments. The only metric that reflects real state is the static `SERVICE_UP` gauge (always 1).

### `.env.example` does not exist

The root `README.md` instructs new developers to run `cp .env.example .env`. No `.env.example` file exists in the repository. Developers must construct their `.env` manually or discover the required variables from `docker-compose.yml`.

---

## billing-service — DB connection bugs (fixed 2026-05-25)

### Wrong default port in `config.py`

`db_port` defaulted to `3307` instead of `3306`. Within the Docker network, `billing-service` connects to `billing-db` on the container's internal port 3306 — the `3307:3306` host mapping is irrelevant for container-to-container traffic. The root `docker-compose.yml` overrides this with `DB_PORT=3306`, so the service ran fine in Docker, but any deployment without that env var (local dev, unit tests) would get a connection-refused error.

**Fixed:** `billing-service/src/config.py:9` — changed `default=3307` to `default=3306`.

### FK type mismatch in `billingdb.sql`

`Rates.scope` (varchar 50) had a `FOREIGN KEY ... REFERENCES Provider(id)` where `Provider.id` is int(11). The `scope` column intentionally stores both `'ALL'` (for general rates) and provider ID strings — it can never satisfy a FK to an integer primary key. MyISAM silently ignores FK constraints at runtime, so no insert failures occurred, but the schema definition was incorrect and would break immediately if the engine were ever switched to InnoDB.

**Fixed:** `billing-service/billingdb.sql` — removed the bogus FK constraint from the `Rates` table definition.
