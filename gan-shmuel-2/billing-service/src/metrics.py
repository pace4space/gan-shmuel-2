"""Basic Prometheus metrics for billing service."""

from prometheus_client import Counter, Gauge, Histogram, generate_latest
from fastapi.responses import PlainTextResponse


# Basic uptime and health metrics
REQUEST_COUNT = Counter(
    'billing_service_requests_total',
    'Total number of requests',
    ['method', 'endpoint', 'status_code']
)

SERVICE_UP = Gauge(
    'billing_service_up',
    'Service is up and running (1 = up, 0 = down)'
)

# Performance metrics
REQUEST_DURATION = Histogram(
    'billing_service_request_duration_seconds',
    'HTTP request latency in seconds',
    ['method', 'endpoint', 'status_code']
)

# Business metrics
BILLS_GENERATED = Counter(
    'billing_service_bills_generated_total',
    'Bills generated',
    ['provider_id']
)

BILL_AMOUNT_AGOROT = Histogram(
    'billing_service_bill_amount_agorot',
    'Bill total amounts in agorot',
    buckets=[0, 1000, 5000, 10000, 50000, 100000, 500000, 1000000]
)

WEIGHT_CLIENT_ERRORS = Counter(
    'billing_service_weight_client_errors_total',
    'Failures calling the weight service'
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