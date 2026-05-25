# Case 3 Stage 1 — Provider Registration Service: Completion Report

## Status: COMPLETE ✓

Branch: `case3`  
Commit: `2077223`  
Service port: 5004 | DB port: 5432 (PostgreSQL 15)

---

## Requirements Checklist

### Step 1: Database Setup & Connection
- [x] PostgreSQL database via `schema.sql` (UUID primary key, JSONB products, status CHECK constraint, indexes)
- [x] asyncpg connection pool initialized on FastAPI lifespan startup
- [x] JSONB codec registered on pool init — Python lists round-trip correctly through DB
- [x] `registration-db` Docker service with health check (`pg_isready`)
- [x] `registration_data` named volume for persistence

### Step 2: Candidate Registration API (`POST /candidates`)
- [x] Accepts all required fields: company_name, contact_email, phone, products, truck_count, capacity_tons_per_day, location
- [x] Optional: description
- [x] Validation mirrors DB constraints: truck_count 1–50, capacity 10–1000
- [x] Returns 201 `{"candidate_id": "uuid", "status": "pending"}`
- [x] Returns 409 on duplicate contact_email (DB UniqueViolationError caught)

### Step 3: Candidate Management API (`GET /candidates`)
- [x] Returns `{"candidates": [...], "pagination": {"total", "limit", "offset"}}`
- [x] Filter by `?status=pending|approved|rejected` (validated with regex pattern)
- [x] Filter by `?product=apples` (JSONB `@>` contains query)
- [x] Pagination: `?limit=20&offset=0` (limit max 100)
- [x] Sorted by `created_at DESC`

### Step 4: Provider Approval Integration (`POST /candidates/{id}/approve`)
- [x] Calls `POST http://billing-service:5002/provider` with `{"name": company_name}`
- [x] On success: updates candidate status → "approved", stores provider_id, sets approved_at
- [x] Returns `{"candidate_id": "uuid", "status": "approved", "provider_id": "10001"}`
- [x] 404 if candidate not found
- [x] 409 if candidate already approved
- [x] 502 if billing service call fails (no silent degradation)

---

## Verified Tests (All Passing)

| Test | Input | Expected | Result |
|------|-------|----------|--------|
| Health check | `GET /health` | `{"status":"healthy"}` | PASS |
| Register candidate | POST with full payload | 201 + UUID | PASS |
| Duplicate email | POST same email again | 409 | PASS |
| List all | `GET /candidates` | 2 candidates, pagination | PASS |
| Filter by product | `?product=apples` | 1 result (ABC Fruits) | PASS |
| Filter by status | `?status=pending` | total: 2 | PASS |
| Approve | `POST /candidates/{id}/approve` | 200 + provider_id=10001 | PASS |
| Provider in billing | `GET /bill/10001` | "ABC Fruits Ltd" exists | PASS |
| Approve again (409) | Re-approve same candidate | 409 already approved | PASS |
| Approve missing (404) | UUID 000…000 | 404 not found | PASS |

---

## Architecture Decisions

| Decision | Reason |
|----------|--------|
| asyncpg over psycopg2 | Native async — no `run_in_executor` wrapping needed |
| HTTP 502 on billing failure | Consistency — candidate stays `pending`, caller retries |
| JSONB codec on pool init | asyncpg returns JSONB as raw string by default; codec auto-decodes to Python list |
| `RETURNING id` on INSERT | UUID generated server-side by `uuid_generate_v4()` |
| Dynamic WHERE for filters | Parameterized `$N` args — safe from injection |

---

## Bug Caught During Implementation

**JSONB returns characters not list:** asyncpg returns JSONB columns as raw strings by default. Without a codec, `list(record["products"])` iterates over the string characters. Fixed by registering `set_type_codec("jsonb", encoder=json.dumps, decoder=json.loads)` on the pool's `init` hook.

---

## Files Created

```
provider-registration/
├── Dockerfile                     # Two-stage build, uv, port 5004
├── pyproject.toml                 # asyncpg, httpx, fastapi, pydantic-settings
├── schema.sql                     # PostgreSQL schema (UUID, JSONB, CHECK constraints)
├── CLAUDE.md
└── src/
    ├── main.py                    # FastAPI app, lifespan, CORS, metrics middleware
    ├── config.py                  # pydantic-settings, DB + billing URL config
    ├── database.py                # asyncpg pool, JSONB codec, execute_query()
    ├── metrics.py                 # Prometheus counters/histograms
    ├── models/
    │   ├── database.py            # Candidate dataclass
    │   ├── schemas.py             # Pydantic Create/Response schemas
    │   └── repositories.py       # CandidateRepository (create, list, get, approve)
    ├── routers/
    │   ├── health.py              # GET /health
    │   └── candidates.py         # POST/GET /candidates, POST /approve
    ├── services/
    │   └── billing_client.py     # httpx client → billing POST /provider
    └── utils/
        └── exceptions.py         # NotFoundError, DuplicateError, AlreadyApprovedError, BillingServiceError
```

**Also updated:**
- `docker-compose.yml` — added `registration-db` (PostgreSQL) + `provider-registration` services + `registration_data` volume
- `monitoring/prometheus/prometheus.yml` — added `provider-registration` scrape target

---

## Known Edge Case (Future Work)

If billing succeeds (provider created) but the local UPDATE fails, the candidate stays `pending`. On retry, billing returns 409 (duplicate name). Mitigation: query billing for existing provider by name before creating on each approve attempt.
