# Onboarding — Gan Shmuel Weight Management System

Welcome. This document is your first hour. Read it top to bottom before opening any service code.

---

## Your first hour — what to read, in what order

1. **This file** — orientation before anything else.
2. [README.md](README.md) — system overview, ports, and the quick-start commands.
3. [docker-compose.yml](docker-compose.yml) — the ground truth of what actually runs. The env vars it references tell you exactly what configuration the system needs.
4. [CLAUDE.md](CLAUDE.md) — architecture, data flow, and the core business rules (weighing formula, billing rate logic, shift management).
5. **Pick one service CLAUDE.md** to go deep — see the "Pick a service" section below.

---

## Run it locally — minimum steps to bring the system up

### 1. Create your `.env` file

The README references a `.env.example` that does not exist. Create `.env` manually at the repo root with at minimum:

```bash
# MySQL shared root password
MYSQL_ROOT_PASSWORD=root123

# Weight Service DB
WEIGHT_DB_NAME=weight_db
WEIGHT_DB_USER=weight_user
WEIGHT_DB_PASSWORD=weight_password

# Billing Service DB
BILLING_DB_NAME=billing_db
BILLING_DB_USER=billing_user
BILLING_DB_PASSWORD=billing_password

# Shift Service DB
SHIFT_DB_NAME=shift_db
SHIFT_DB_USER=shift_user
SHIFT_DB_PASSWORD=shift_password

# Inter-service URLs (used by billing-service and shift-service)
WEIGHT_SERVICE_URL=http://weight-service:5001
BILLING_SERVICE_URL=http://billing-service:5002
SHIFT_SERVICE_URL=http://shift-service:5003

# Redis (used by shift-service)
REDIS_URL=redis://shift-redis:6379/0

# Billing file upload directory
UPLOAD_DIRECTORY=/in

# Grafana
GRAFANA_ADMIN_PASSWORD=admin
```

### 2. Build and start everything

```bash
docker-compose up -d --build
```

This starts: Weight Service (5001), Billing Service (5002), Shift Service (5003), Frontend (3000), three MySQL databases, Redis, Prometheus (9090), and Grafana (3001).

### 3. Verify each service is healthy

```bash
curl http://localhost:5001/health
curl http://localhost:5002/health
curl http://localhost:5003/health
```

All three should return a 200 response. If a service is unhealthy, check its logs:

```bash
docker-compose logs weight-service
docker-compose logs billing-service
docker-compose logs shift-service
```

### 4. (Optional) Populate test data

```bash
docker-compose --profile populate up populate-data
```

This seeds providers, trucks, rates, operators, shifts, and a set of complete IN/OUT weighing sessions.

### 5. Open the system

- Frontend: http://localhost:3000
- Weight Service API docs: http://localhost:5001/docs
- Billing Service API docs: http://localhost:5002/docs
- Shift Service API docs: http://localhost:5003/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001 (admin / the password you set above)

---

## Pick a service to dive into

### weight-service (port 5001)

The heartbeat of the system. Trucks check in when they arrive loaded with fruit (`direction=in`), unload, then check out empty (`direction=out`). This service records both weights, links them by a session UUID, and calculates net fruit yield per session by subtracting tare weights. Container tare data is pre-loaded in bulk via CSV or JSON files dropped into a shared `/in` directory. Everything downstream — billing, shift performance — is derived from what this service records. Start here if you want to understand the core data model.

### billing-service (port 5002)

Turns weight readings into money. Providers (fruit suppliers) register their trucks here. When you request a bill for a provider over a date range, the service calls the weight service to fetch all transactions for that period, filters to trucks belonging to that provider, looks up the applicable rate per produce type (provider-specific rates override catch-all rates), multiplies neto weight by rate, and returns a payment total. Rates are managed via Excel file upload. Start here if you want to understand how commercial data is structured.

### shift-service (port 5003)

Tracks who is operating the weighbridge and how they're performing. Operators start and end shifts through this service. Performance metrics — transaction counts, total weight processed, trucks handled, error rate — are derived on demand by querying the weight service for the shift's time window and calculating deltas from a baseline snapshot taken at shift start. Redis caches the current active shift for fast lookups. Start here if you want to understand the operational and HR side of the system.

---

## Known weirdness

These are bugs and foot-guns found by auditing the code against the docs. They are not yet fixed — be aware of them.

**`GET /weight` crashes on every call (weight-service)**
The query router constructs `WeightQueryParams` with `from_datetime=` and `to_datetime=` as keyword arguments, but the Pydantic model defines the fields as `from_time` and `to_time`. Every call to `GET /weight` raises a validation error and returns a 500. This is the primary query endpoint.

**Two conflicting neto formulas (weight-service)**
`calculate_net_weight()` computes `neto = bruto_in - bruto_out` (ignoring container tara entirely). `SessionRepository._create_out_transaction` computes `neto = bruto_in - truck_tara - container_tara`. Both code paths exist independently and produce different numbers.

**Exception classes defined twice, router catches the wrong one (weight-service)**
Business logic exceptions like `WeighingSequenceError` are defined in both `weight_service.py` (local) and `utils/exceptions.py`. The router imports from `utils/exceptions.py` but the service raises the local versions. The `except` blocks in the router never fire — every business error falls through to a generic 500.

**Silent bill generation when weight service is unreachable (billing-service)**
If the weight service is down or times out, `generate_bill` catches the exception, sets transactions to `[]`, and returns HTTP 200 with `total: 0`. The caller has no way to distinguish "provider had no activity" from "weight service was unreachable." Bills can be generated that are silently empty.

**Rate upload can empty the rate table (billing-service)**
`POST /rates` runs `DELETE FROM Rates` and then inserts new rows one by one with no transaction wrapper and autocommit on. If any row fails mid-upload, the old rates are gone and the table is left partially populated or empty.

**Shift metrics baseline is always zero (shift-service)**
At shift start, the service calls `calculate_shift_metrics(shift.start_time, shift.start_time)` — identical from and to timestamps. The weight service returns zero records for a zero-width time window, so the baseline is always zero and the per-shift delta equals the cumulative total.

**`avg_processing_time_sec` is hardcoded, not measured (shift-service)**
The field is always `480` (8 minutes) for any non-empty shift. It is not calculated from actual timestamps.

**`/metrics` endpoint is broken in all three services**
`get_metrics()` constructs and returns a `PlainTextResponse` object, but the FastAPI route already declares `response_class=PlainTextResponse`. FastAPI wraps the object in another response, producing garbled output instead of Prometheus metrics text. Prometheus scraping will fail.

For the full doc-vs-code audit, see [docs/drift.md](docs/drift.md).
