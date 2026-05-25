"""Basic Prometheus metrics for shift service."""

from prometheus_client import Counter, Gauge, Histogram, generate_latest
from fastapi.responses import PlainTextResponse


# Basic uptime and health metrics
REQUEST_COUNT = Counter(
    'shift_service_requests_total',
    'Total number of requests',
    ['method', 'endpoint', 'status_code']
)

SERVICE_UP = Gauge(
    'shift_service_up',
    'Service is up and running (1 = up, 0 = down)'
)

# Performance metrics
REQUEST_DURATION = Histogram(
    'shift_service_request_duration_seconds',
    'HTTP request latency in seconds',
    ['method', 'endpoint', 'status_code']
)

# Business metrics
SHIFTS_STARTED = Counter(
    'shift_service_shifts_started_total',
    'Shifts started',
    ['shift_type']
)

SHIFTS_ENDED = Counter(
    'shift_service_shifts_ended_total',
    'Shifts ended',
    ['shift_type']
)

ACTIVE_SHIFT = Gauge(
    'shift_service_active_shift',
    '1 if a shift is currently active, 0 otherwise'
)

CURRENT_TRANSACTIONS = Gauge(
    'shift_service_current_transactions',
    'Transactions in current shift'
)

CURRENT_WEIGHT_KG = Gauge(
    'shift_service_current_weight_kg',
    'Total weight processed in current shift (kg)'
)

CURRENT_TRUCKS = Gauge(
    'shift_service_current_trucks_processed',
    'Trucks processed in current shift'
)

# Set service as up when module is loaded
SERVICE_UP.set(1)


def record_request_metrics(method: str, endpoint: str, status_code: int):
    """Record basic request metrics."""
    REQUEST_COUNT.labels(method=method, endpoint=endpoint, status_code=status_code).inc()


def get_metrics() -> PlainTextResponse:
    """Return Prometheus metrics."""
    return PlainTextResponse(
        generate_latest(),
        media_type="text/plain; version=0.0.4; charset=utf-8"
    )