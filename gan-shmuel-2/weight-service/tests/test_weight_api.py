"""Tests for weight recording API endpoints."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.main import app
from src.models.database import Container, Transaction


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


class TestWeightEndpoint:
    """Test weight recording endpoint."""

    def test_record_weight_in_direction_success(self, client):
        """Test successful IN direction weighing."""
        request_data = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "C001,C002",
            "weight": 5000,
            "unit": "kg",
            "produce": "apples"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["direction"] == "in"
        assert data["truck"] == "ABC123"
        assert data["gross_weight"] == 5000
        assert "session_id" in data
        assert data["net_weight"] == "na"  # No net weight for IN

    def test_record_weight_out_direction_success(self, client):
        """Test successful OUT direction weighing."""
        # First create an IN session
        in_request = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "C001,C002",
            "weight": 5000,
            "unit": "kg",
            "produce": "apples"
        }
        in_response = client.post("/weight", json=in_request)
        assert in_response.status_code == 200
        
        # Then create matching OUT session
        out_request = {
            "direction": "out",
            "truck": "ABC123",
            "containers": "C001,C002",
            "weight": 4500,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=out_request)
        
        assert response.status_code == 200
        data = response.json()
        assert data["direction"] == "out"
        assert data["truck"] == "ABC123"
        assert data["gross_weight"] == 4500
        assert data["net_weight"] != "na"  # Should have calculated net weight

    def test_record_weight_none_direction_success(self, client):
        """Test successful NONE direction weighing."""
        request_data = {
            "direction": "none",
            "containers": "C001,C002",
            "weight": 100,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["direction"] == "none"
        assert data["truck"] == "na"
        assert data["gross_weight"] == 100

    def test_record_weight_invalid_direction(self, client):
        """Test invalid direction handling."""
        request_data = {
            "direction": "invalid",
            "truck": "ABC123",
            "containers": "C001",
            "weight": 5000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 422  # Validation error

    def test_record_weight_negative_weight(self, client):
        """Test negative weight validation."""
        request_data = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "C001",
            "weight": -100,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 422  # Validation error

    def test_record_weight_empty_containers(self, client):
        """Test empty container list validation."""
        request_data = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "",
            "weight": 5000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 422  # Validation error

    def test_record_weight_out_without_in(self, client):
        """Test OUT without matching IN session."""
        request_data = {
            "direction": "out",
            "truck": "NONEXISTENT",
            "containers": "C001",
            "weight": 4500,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 400
        assert "Invalid weighing sequence" in response.json()["detail"]

    def test_record_weight_with_force_flag(self, client):
        """Test force flag functionality."""
        # First create normal session
        request_data = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "C001",
            "weight": 5000,
            "unit": "kg"
        }
        client.post("/weight", json=request_data)
        
        # Try to create duplicate without force
        response = client.post("/weight", json=request_data)
        assert response.status_code == 400
        
        # Try with force flag
        request_data["force"] = True
        response = client.post("/weight", json=request_data)
        assert response.status_code == 200

    def test_record_weight_unit_conversion(self, client):
        """Test weight unit conversion."""
        request_data = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "C001",
            "weight": 2205,  # ~1000 kg
            "unit": "lbs"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        # Should be converted to kg
        assert abs(data["gross_weight"] - 1000) < 10  # Allow for rounding

    def test_record_weight_unknown_containers(self, client):
        """Test handling of unknown containers."""
        request_data = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "UNKNOWN001,UNKNOWN002",
            "weight": 5000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        
        # Should still work but warn about unknown containers
        assert response.status_code == 200
        # Net weight calculation might be affected