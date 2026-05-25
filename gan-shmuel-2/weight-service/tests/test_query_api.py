"""Tests for query and reporting API endpoints."""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta

from src.main import app


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


class TestQueryWeightEndpoint:
    """Test weight query endpoint."""

    def test_query_all_transactions(self, client):
        """Test querying all transactions without filters."""
        response = client.get("/weight")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_query_with_date_range(self, client):
        """Test querying with date range."""
        # Use valid date format: yyyymmddhhmmss
        from_date = "20241201000000"
        to_date = "20241231235959"
        
        response = client.get(f"/weight?from={from_date}&to={to_date}")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_query_with_direction_filter(self, client):
        """Test querying with direction filter."""
        response = client.get("/weight?filter=in,out")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # All returned transactions should have direction 'in' or 'out'
        for transaction in data:
            assert transaction["direction"] in ["in", "out"]

    def test_query_with_single_direction_filter(self, client):
        """Test querying with single direction filter."""
        response = client.get("/weight?filter=in")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # All returned transactions should have direction 'in'
        for transaction in data:
            assert transaction["direction"] == "in"

    def test_query_with_all_parameters(self, client):
        """Test querying with all parameters."""
        from_date = "20241201000000"
        to_date = "20241231235959"
        
        response = client.get(f"/weight?from={from_date}&to={to_date}&filter=in,out")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_query_invalid_date_format(self, client):
        """Test invalid date format handling."""
        response = client.get("/weight?from=invalid-date")
        
        assert response.status_code == 400
        assert "Invalid date range" in response.json()["detail"]

    def test_query_invalid_date_range(self, client):
        """Test invalid date range (from > to)."""
        from_date = "20241231235959"
        to_date = "20241201000000"
        
        response = client.get(f"/weight?from={from_date}&to={to_date}")
        
        assert response.status_code == 400
        assert "Invalid date range" in response.json()["detail"]

    def test_query_invalid_filter_direction(self, client):
        """Test invalid filter direction."""
        response = client.get("/weight?filter=invalid")
        
        assert response.status_code == 400
        assert "Invalid query parameters" in response.json()["detail"]


class TestItemDetailsEndpoint:
    """Test item details endpoint."""

    def test_get_truck_details(self, client):
        """Test getting truck details."""
        # First create a transaction with this truck
        weight_request = {
            "direction": "in",
            "truck": "TEST123",
            "containers": "C001",
            "weight": 5000,
            "unit": "kg"
        }
        client.post("/weight", json=weight_request)
        
        response = client.get("/item/TEST123")
        
        assert response.status_code == 200
        data = response.json()
        assert data["item_id"] == "TEST123"
        assert data["item_type"] in ["truck", "container"]
        assert "sessions" in data

    def test_get_container_details(self, client):
        """Test getting container details."""
        # First create a transaction with this container
        weight_request = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "TEST_CONTAINER",
            "weight": 5000,
            "unit": "kg"
        }
        client.post("/weight", json=weight_request)
        
        response = client.get("/item/TEST_CONTAINER")
        
        assert response.status_code == 200
        data = response.json()
        assert data["item_id"] == "TEST_CONTAINER"

    def test_get_item_with_date_range(self, client):
        """Test getting item details with date range."""
        from_date = "20241201000000"
        to_date = "20241231235959"
        
        response = client.get(f"/item/TEST123?from={from_date}&to={to_date}")
        
        assert response.status_code in [200, 404]  # May not exist

    def test_get_nonexistent_item(self, client):
        """Test getting details for nonexistent item."""
        response = client.get("/item/NONEXISTENT")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_get_item_invalid_date_range(self, client):
        """Test invalid date range for item query."""
        response = client.get("/item/TEST123?from=invalid-date")
        
        assert response.status_code == 400
        assert "Invalid date range" in response.json()["detail"]


class TestSessionDetailsEndpoint:
    """Test session details endpoint."""

    def test_get_session_details(self, client):
        """Test getting session details."""
        # First create a session
        weight_request = {
            "direction": "in",
            "truck": "SESSION_TEST",
            "containers": "C001",
            "weight": 5000,
            "unit": "kg"
        }
        response = client.post("/weight", json=weight_request)
        session_data = response.json()
        session_id = session_data["session_id"]
        
        response = client.get(f"/session/{session_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["session_id"] == session_id
        assert data["truck"] == "SESSION_TEST"
        assert "gross_weight" in data

    def test_get_nonexistent_session(self, client):
        """Test getting details for nonexistent session."""
        fake_uuid = "12345678-1234-1234-1234-123456789012"
        response = client.get(f"/session/{fake_uuid}")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_get_session_invalid_uuid_format(self, client):
        """Test invalid UUID format for session."""
        response = client.get("/session/invalid-uuid")
        
        assert response.status_code == 400
        assert "Invalid session ID format" in response.json()["detail"]


class TestUnknownContainersEndpoint:
    """Test unknown containers endpoint."""

    def test_get_unknown_containers(self, client):
        """Test getting unknown containers list."""
        response = client.get("/unknown")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # Each item should be a string (container ID)
        for item in data:
            assert isinstance(item, str)

    def test_unknown_containers_after_transaction(self, client):
        """Test unknown containers after creating transaction with unknown containers."""
        # Create transaction with unknown containers
        weight_request = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "UNKNOWN001,UNKNOWN002",
            "weight": 5000,
            "unit": "kg"
        }
        client.post("/weight", json=weight_request)
        
        response = client.get("/unknown")
        
        assert response.status_code == 200
        data = response.json()
        # Should include the unknown containers
        unknown_containers = set(data)
        assert "UNKNOWN001" in unknown_containers or "UNKNOWN002" in unknown_containers


class TestQueryPerformanceAndPagination:
    """Test query performance and pagination."""

    def test_large_date_range_query(self, client):
        """Test query with very large date range."""
        from_date = "20200101000000"
        to_date = "20251231235959"
        
        response = client.get(f"/weight?from={from_date}&to={to_date}")
        
        assert response.status_code == 200
        # Should handle large ranges without timeout

    def test_query_response_format(self, client):
        """Test that query responses have correct format."""
        response = client.get("/weight")
        
        assert response.status_code == 200
        data = response.json()
        
        if data:  # If there are transactions
            transaction = data[0]
            # Verify required fields exist
            required_fields = ["id", "direction", "truck", "containers", "weight", "datetime"]
            for field in required_fields:
                assert field in transaction

    def test_query_results_sorted(self, client):
        """Test that query results are properly sorted."""
        response = client.get("/weight")
        
        assert response.status_code == 200
        data = response.json()
        
        if len(data) > 1:
            # Verify sorting by datetime (assuming descending order)
            for i in range(len(data) - 1):
                first_dt = data[i]["datetime"]
                second_dt = data[i + 1]["datetime"]
                # Compare datetime strings (should be in sortable format)
                assert first_dt >= second_dt