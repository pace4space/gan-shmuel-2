"""Basic Prometheus metrics for weight service."""

from prometheus_client import Counter, Gauge, Histogram, generate_latest
from fastapi.responses import PlainTextResponse


# Basic uptime and health metrics
REQUEST_COUNT = Counter(
    'weight_service_requests_total',
    'Total number of requests',
    ['method', 'endpoint', 'status_code']
)

SERVICE_UP = Gauge(
    'weight_service_up',
    'Service is up and running (1 = up, 0 = down)'
)

# Performance metrics
REQUEST_DURATION = Histogram(
    'weight_service_request_duration_seconds',
    'HTTP request latency in seconds',
    ['method', 'endpoint', 'status_code']
)

# Business metrics
WEIGHINGS_TOTAL = Counter(
    'weight_service_weighings_total',
    'Weighing transactions recorded',
    ['direction']
)

OPEN_SESSIONS = Gauge(
    'weight_service_open_sessions',
    'Sessions with IN direction but no matching OUT'
)

UNKNOWN_CONTAINERS = Gauge(
    'weight_service_unknown_containers',
    'Containers seen in weighings but not in tara registry'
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