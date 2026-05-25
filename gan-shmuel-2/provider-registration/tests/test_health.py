"""Tests for /health and /metrics endpoints."""


def test_health_returns_200(client):
    """Health endpoint should return 200 with required fields."""
    response = client.get("/health")
    assert response.status_code == 200


def test_health_response_fields(client):
    """Health endpoint should include status, service, and version."""
    data = client.get("/health").json()
    assert data["status"] == "healthy"
    assert data["service"] == "provider-registration-service"
    assert "version" in data


def test_metrics_returns_200(client):
    """Metrics endpoint should return 200 with Prometheus-formatted text."""
    response = client.get("/metrics")
    assert response.status_code == 200


def test_metrics_prometheus_format(client):
    """Metrics response should contain Prometheus comment lines."""
    body = client.get("/metrics").text
    assert "#" in body
