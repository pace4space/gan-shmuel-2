from prometheus_client import Counter, Gauge, Histogram, generate_latest

REQUEST_COUNT = Counter(
    "registration_service_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status_code"],
)

REQUEST_DURATION = Histogram(
    "registration_service_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint", "status_code"],
)

SERVICE_UP = Gauge(
    "registration_service_up",
    "Service is up and running (1=up, 0=down)",
)

CANDIDATES_REGISTERED = Counter(
    "registration_service_candidates_registered_total",
    "Total candidates registered",
)

APPROVALS_TOTAL = Counter(
    "registration_service_approvals_total",
    "Total candidates approved and linked to billing",
)

BILLING_CLIENT_ERRORS = Counter(
    "registration_service_billing_client_errors_total",
    "Failures when calling the billing service",
)

SERVICE_UP.set(1)


def record_request_metrics(method: str, endpoint: str, status_code: int) -> None:
    REQUEST_COUNT.labels(
        method=method, endpoint=endpoint, status_code=status_code
    ).inc()


def get_metrics() -> bytes:
    return generate_latest()
