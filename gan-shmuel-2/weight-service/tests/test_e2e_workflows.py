"""End-to-end tests for Weight Service  API workflows."""

import json
import tempfile
from pathlib import Path
from typing import Dict, Any

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


@pytest.fixture
def temp_in_dir(tmp_path):
    """Create temporary /in directory for file uploads."""
    in_dir = tmp_path / "in"
    in_dir.mkdir()
    return in_dir


class TestHealthAndDiscovery:
    """Test system health and API discovery."""

    def test_health_check_works(self, client):
        """Test that health check endpoint returns OK."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "OK"
        assert data["database"] == "OK"

    def test_api_documentation_accessible(self, client):
        """Test that API documentation is accessible."""
        response = client.get("/docs")
        
        assert response.status_code == 200
        assert "Weight Service V2" in response.text
        assert "swagger-ui" in response.text

    def test_openapi_spec_available(self, client):
        """Test that OpenAPI specification is available."""
        response = client.get("/openapi.json")
        
        assert response.status_code == 200
        spec = response.json()
        assert spec["info"]["title"] == "Weight Service V2"
        assert "paths" in spec
        assert "/weight" in spec["paths"]
        assert "/health" in spec["paths"]


class TestEmptySystemState:
    """Test system behavior when no data exists."""

    def test_empty_weight_query(self, client):
        """Test querying weights when no transactions exist."""
        response = client.get("/weight")
        
        assert response.status_code == 200
        data = response.json()
        assert data == []

    def test_empty_unknown_containers(self, client):
        """Test unknown containers when no transactions exist."""
        response = client.get("/unknown")
        
        assert response.status_code == 200
        data = response.json()
        assert data == []

    def test_nonexistent_item_lookup(self, client):
        """Test looking up non-existent items."""
        response = client.get("/item/NONEXISTENT")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_nonexistent_session_lookup(self, client):
        """Test looking up non-existent sessions."""
        fake_uuid = "12345678-1234-1234-1234-123456789012"
        response = client.get(f"/session/{fake_uuid}")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]


class TestInputValidation:
    """Test comprehensive input validation."""

    def test_invalid_truck_license_rejected(self, client):
        """Test that invalid truck license formats are rejected."""
        invalid_licenses = [
            "FRESH_TEST",  # Too long/invalid format
            "",  # Empty
            "A",  # Too short
            "123456789012345678901",  # Way too long
        ]
        
        for invalid_license in invalid_licenses:
            request_data = {
                "direction": "in",
                "truck": invalid_license,
                "containers": "C001",
                "weight": 5000,
                "unit": "kg"
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 422
            detail = response.json()["detail"]
            assert any("truck" in str(error).lower() for error in detail)

    def test_negative_weight_rejected(self, client):
        """Test that negative weights are rejected."""
        request_data = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "C001",
            "weight": -1000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        assert response.status_code == 422

    def test_zero_weight_rejected(self, client):
        """Test that zero weights are rejected."""
        request_data = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "C001",
            "weight": 0,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        assert response.status_code == 422

    def test_empty_containers_rejected(self, client):
        """Test that empty container lists are rejected."""
        request_data = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "",
            "weight": 5000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        assert response.status_code == 422

    def test_invalid_direction_rejected(self, client):
        """Test that invalid directions are rejected."""
        request_data = {
            "direction": "invalid",
            "truck": "ABC123",
            "containers": "C001",
            "weight": 5000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        assert response.status_code == 422

    def test_invalid_unit_rejected(self, client):
        """Test that invalid units are rejected."""
        request_data = {
            "direction": "in",
            "truck": "ABC123",
            "containers": "C001",
            "weight": 5000,
            "unit": "tons"  # Invalid unit
        }
        
        response = client.post("/weight", json=request_data)
        assert response.status_code == 422


class TestBasicWeighingWorkflow:
    """Test basic weighing operations."""

    def test_successful_in_transaction(self, client):
        """Test successful IN direction weighing."""
        request_data = {
            "direction": "in",
            "truck": "TEST001",
            "containers": "C001,C002",
            "weight": 8000,
            "unit": "kg",
            "produce": "apples"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["truck"] == "TEST001"
        assert data["bruto"] == 8000
        assert data["truck_tara"] is None
        assert data["neto"] is None
        assert "id" in data  # Session ID

    def test_transaction_appears_in_query(self, client):
        """Test that created transactions appear in queries."""
        # Create transaction
        request_data = {
            "direction": "in",
            "truck": "QUERY001",
            "containers": "C100,C200",
            "weight": 7000,
            "unit": "kg",
            "produce": "oranges"
        }
        
        create_response = client.post("/weight", json=request_data)
        assert create_response.status_code == 200
        session_id = create_response.json()["id"]
        
        # Query transactions
        query_response = client.get("/weight")
        assert query_response.status_code == 200
        
        transactions = query_response.json()
        assert len(transactions) >= 1
        
        # Find our transaction
        our_transaction = next((t for t in transactions if t["id"] == session_id), None)
        assert our_transaction is not None
        assert our_transaction["direction"] == "in"
        assert our_transaction["bruto"] == 7000
        assert our_transaction["neto"] == "na"
        assert our_transaction["produce"] == "oranges"
        assert our_transaction["containers"] == ["C100", "C200"]

    def test_unknown_containers_detected(self, client):
        """Test that unknown containers are properly detected."""
        # Create transaction with unknown containers
        request_data = {
            "direction": "in",
            "truck": "UNK001",
            "containers": "UNKNOWN001,UNKNOWN002",
            "weight": 6000,
            "unit": "kg"
        }
        
        client.post("/weight", json=request_data)
        
        # Check unknown containers
        response = client.get("/unknown")
        assert response.status_code == 200
        
        unknown = response.json()
        assert "UNKNOWN001" in unknown
        assert "UNKNOWN002" in unknown

    def test_truck_item_lookup(self, client):
        """Test looking up truck information."""
        # Create transaction
        request_data = {
            "direction": "in",
            "truck": "LOOKUP001",
            "containers": "C300",
            "weight": 5500,
            "unit": "kg"
        }
        
        create_response = client.post("/weight", json=request_data)
        session_id = create_response.json()["id"]
        
        # Look up truck
        response = client.get("/item/LOOKUP001")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == "LOOKUP001"
        assert data["tara"] == "na"  # Trucks don't have tare weights
        assert session_id in data["sessions"]


class TestBusinessLogicValidation:
    """Test business logic and sequence validation."""

    def test_out_without_in_rejected(self, client):
        """Test that OUT without matching IN is rejected."""
        request_data = {
            "direction": "out",
            "truck": "NOTIN001",
            "containers": "C001",
            "weight": 4000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 400
        assert "Invalid weighing sequence" in response.json()["detail"]

    def test_out_with_unknown_containers_rejected(self, client):
        """Test that OUT with unknown containers is rejected."""
        # First create IN transaction
        in_request = {
            "direction": "in",
            "truck": "BIZLOGIC001",
            "containers": "UNKN001,UNKN002",
            "weight": 8000,
            "unit": "kg"
        }
        
        in_response = client.post("/weight", json=in_request)
        assert in_response.status_code == 200
        
        # Try OUT with same unknown containers
        out_request = {
            "direction": "out",
            "truck": "BIZLOGIC001",
            "containers": "UNKN001,UNKN002",
            "weight": 7000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=out_request)
        
        assert response.status_code == 400
        assert "Unknown container weights" in response.json()["detail"]

    def test_none_direction_works_standalone(self, client):
        """Test that NONE direction works without sequence validation."""
        request_data = {
            "direction": "none",
            "containers": "C500,C600",
            "weight": 200,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["truck"] == "na"
        assert data["bruto"] == 200

    def test_unit_conversion_lbs_to_kg(self, client):
        """Test that pounds are converted to kilograms."""
        request_data = {
            "direction": "in",
            "truck": "CONVERT001",
            "containers": "C001",
            "weight": 2204,  # Approximately 1000 kg
            "unit": "lbs"
        }
        
        response = client.post("/weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        # Should be approximately 1000 kg (allowing for conversion rounding)
        assert abs(data["bruto"] - 1000) < 10


class TestBatchUploadWorkflow:
    """Test batch file upload functionality."""

    def test_nonexistent_file_rejected(self, client):
        """Test that non-existent files are rejected."""
        request_data = {"file": "nonexistent.json"}
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 400
        assert "File not found" in response.json()["detail"]

    def test_invalid_file_extension_rejected(self, client):
        """Test that invalid file extensions are rejected."""
        request_data = {"file": "containers.txt"}
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 400
        assert "Invalid file format" in response.json()["detail"]

    def test_path_traversal_prevented(self, client):
        """Test that path traversal attacks are prevented."""
        request_data = {"file": "../../../etc/passwd"}
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 400
        # Should reject the path traversal attempt


class TestQueryAndFiltering:
    """Test query functionality and filtering."""

    def test_query_with_direction_filter(self, client):
        """Test querying transactions with direction filters."""
        # Create multiple transactions
        in_request = {
            "direction": "in",
            "truck": "FILTER001",
            "containers": "C001",
            "weight": 5000,
            "unit": "kg"
        }
        client.post("/weight", json=in_request)
        
        none_request = {
            "direction": "none",
            "containers": "C002",
            "weight": 100,
            "unit": "kg"
        }
        client.post("/weight", json=none_request)
        
        # Query only IN transactions
        response = client.get("/weight?filter=in")
        
        assert response.status_code == 200
        transactions = response.json()
        
        # All returned transactions should be 'in' direction
        for transaction in transactions:
            assert transaction["direction"] == "in"

    def test_query_with_invalid_filter_rejected(self, client):
        """Test that invalid filter directions are rejected."""
        response = client.get("/weight?filter=invalid")
        
        assert response.status_code == 400
        assert "Invalid query parameters" in response.json()["detail"]

    def test_query_with_date_range(self, client):
        """Test querying with date range parameters."""
        # Test with valid date format
        response = client.get("/weight?from=20241201000000&to=20241231235959")
        
        assert response.status_code == 200
        # Should return list (may be empty)
        assert isinstance(response.json(), list)

    def test_invalid_date_format_rejected(self, client):
        """Test that invalid date formats are rejected."""
        response = client.get("/weight?from=invalid-date")
        
        assert response.status_code == 400
        assert "Invalid date range" in response.json()["detail"]

    def test_invalid_date_range_rejected(self, client):
        """Test that invalid date ranges (from > to) are rejected."""
        response = client.get("/weight?from=20241231235959&to=20241201000000")
        
        assert response.status_code == 400
        assert "Invalid date range" in response.json()["detail"]


class TestSessionManagement:
    """Test session-related functionality."""

    def test_invalid_session_uuid_rejected(self, client):
        """Test that invalid session UUIDs are rejected."""
        response = client.get("/session/invalid-uuid")
        
        assert response.status_code == 400
        assert "Invalid session ID format" in response.json()["detail"]

    def test_session_created_for_in_transaction(self, client):
        """Test that sessions are created for IN transactions."""
        request_data = {
            "direction": "in",
            "truck": "SESSION001",
            "containers": "C001",
            "weight": 6000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        assert response.status_code == 200
        
        session_id = response.json()["id"]
        assert len(session_id) == 36  # UUID length
        assert session_id.count("-") == 4  # UUID format


class TestCompleteWorkflows:
    """Test complete end-to-end workflows."""

    def test_complete_weighing_lifecycle(self, client):
        """Test a complete weighing lifecycle from start to finish."""
        truck_id = "LIFECYCLE001"
        containers = "C001,C002"
        
        # Step 1: Verify empty state
        initial_response = client.get("/weight")
        initial_count = len(initial_response.json())
        
        unknown_response = client.get("/unknown")
        initial_unknowns = set(unknown_response.json())
        
        # Step 2: Create IN transaction
        in_request = {
            "direction": "in",
            "truck": truck_id,
            "containers": containers,
            "weight": 9000,
            "unit": "kg",
            "produce": "bananas"
        }
        
        in_response = client.post("/weight", json=in_request)
        assert in_response.status_code == 200
        
        in_data = in_response.json()
        session_id = in_data["id"]
        assert in_data["truck"] == truck_id
        assert in_data["bruto"] == 9000
        
        # Step 3: Verify transaction appears in queries
        query_response = client.get("/weight")
        assert len(query_response.json()) == initial_count + 1
        
        # Step 4: Verify unknown containers detected
        unknown_response = client.get("/unknown")
        current_unknowns = set(unknown_response.json())
        new_unknowns = current_unknowns - initial_unknowns
        assert "C001" in new_unknowns
        assert "C002" in new_unknowns
        
        # Step 5: Verify truck information
        truck_response = client.get(f"/item/{truck_id}")
        assert truck_response.status_code == 200
        
        truck_data = truck_response.json()
        assert truck_data["id"] == truck_id
        assert session_id in truck_data["sessions"]
        
        # Step 6: Try OUT without container weights (should fail)
        out_request = {
            "direction": "out",
            "truck": truck_id,
            "containers": containers,
            "weight": 8000,
            "unit": "kg"
        }
        
        out_response = client.post("/weight", json=out_request)
        assert out_response.status_code == 400
        assert "Unknown container weights" in out_response.json()["detail"]
        
        # Step 7: Verify system state consistency
        final_query = client.get("/weight")
        assert len(final_query.json()) == initial_count + 1  # Only the IN transaction

    def test_force_flag_override(self, client):
        """Test that force flag can override business rules."""
        truck_id = "FORCE001"
        
        # Create initial transaction
        request_data = {
            "direction": "in",
            "truck": truck_id,
            "containers": "C001",
            "weight": 5000,
            "unit": "kg"
        }
        
        first_response = client.post("/weight", json=request_data)
        assert first_response.status_code == 200
        
        # Try duplicate without force (should fail)
        duplicate_response = client.post("/weight", json=request_data)
        assert duplicate_response.status_code == 400
        
        # Try with force flag (should succeed)
        request_data["force"] = True
        force_response = client.post("/weight", json=request_data)
        assert force_response.status_code == 200
        
        # Should have different session IDs
        first_session = first_response.json()["id"]
        force_session = force_response.json()["id"]
        assert first_session != force_session

    def test_multiple_containers_handling(self, client):
        """Test handling of multiple containers in transactions."""
        containers = "C001,C002,C003,C004,C005"
        
        request_data = {
            "direction": "in",
            "truck": "MULTI001",
            "containers": containers,
            "weight": 12000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=request_data)
        assert response.status_code == 200
        
        # Verify transaction
        query_response = client.get("/weight")
        transactions = query_response.json()
        
        our_transaction = next((t for t in transactions if t.get("id") == response.json()["id"]), None)
        assert our_transaction is not None
        assert len(our_transaction["containers"]) == 5
        assert "C001" in our_transaction["containers"]
        assert "C005" in our_transaction["containers"]
        
        # Verify all containers appear in unknown list
        unknown_response = client.get("/unknown")
        unknowns = unknown_response.json()
        for container in ["C001", "C002", "C003", "C004", "C005"]:
            assert container in unknowns

    def test_concurrent_transactions_different_trucks(self, client):
        """Test handling multiple concurrent transactions for different trucks."""
        trucks = ["CONC001", "CONC002", "CONC003"]
        session_ids = []
        
        # Create multiple IN transactions
        for i, truck in enumerate(trucks):
            request_data = {
                "direction": "in",
                "truck": truck,
                "containers": f"C{i+1}00,C{i+1}01",
                "weight": 5000 + i * 1000,
                "unit": "kg"
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
            session_ids.append(response.json()["id"])
        
        # Verify all transactions exist
        query_response = client.get("/weight")
        transactions = query_response.json()
        
        for session_id in session_ids:
            assert any(t["id"] == session_id for t in transactions)
        
        # Verify each truck has its session
        for truck in trucks:
            truck_response = client.get(f"/item/{truck}")
            assert truck_response.status_code == 200
            
            truck_data = truck_response.json()
            assert truck_data["id"] == truck
            assert len(truck_data["sessions"]) >= 1


class TestErrorHandlingAndRecovery:
    """Test error handling and system recovery."""

    def test_malformed_json_rejected(self, client):
        """Test that malformed JSON requests are rejected."""
        response = client.post(
            "/weight",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 422

    def test_missing_required_fields_rejected(self, client):
        """Test that requests with missing required fields are rejected."""
        incomplete_requests = [
            {"direction": "in", "containers": "C001", "weight": 5000},  # Missing truck
            {"direction": "in", "truck": "ABC123", "weight": 5000},  # Missing containers
            {"direction": "in", "truck": "ABC123", "containers": "C001"},  # Missing weight
            {"truck": "ABC123", "containers": "C001", "weight": 5000},  # Missing direction
        ]
        
        for request_data in incomplete_requests:
            response = client.post("/weight", json=request_data)
            assert response.status_code == 422

    def test_system_handles_edge_case_weights(self, client):
        """Test system handling of edge case weight values."""
        edge_cases = [
            {"weight": 1, "should_work": True},  # Minimum valid weight
            {"weight": 1000000, "should_work": True},  # Very large weight
        ]
        
        for case in edge_cases:
            request_data = {
                "direction": "in",
                "truck": "EDGE001",
                "containers": "C001",
                "weight": case["weight"],
                "unit": "kg"
            }
            
            response = client.post("/weight", json=request_data)
            
            if case["should_work"]:
                assert response.status_code == 200
                assert response.json()["bruto"] == case["weight"]
            else:
                assert response.status_code in [400, 422]

    def test_system_state_consistency_after_errors(self, client):
        """Test that system maintains consistency after errors."""
        # Get initial state
        initial_response = client.get("/weight")
        initial_count = len(initial_response.json())
        
        # Try several invalid operations
        invalid_requests = [
            {"direction": "invalid", "truck": "ABC123", "containers": "C001", "weight": 5000},
            {"direction": "in", "truck": "", "containers": "C001", "weight": 5000},
            {"direction": "in", "truck": "ABC123", "containers": "", "weight": 5000},
            {"direction": "in", "truck": "ABC123", "containers": "C001", "weight": -100},
        ]
        
        for request_data in invalid_requests:
            response = client.post("/weight", json=request_data)
            assert response.status_code in [400, 422]
        
        # Verify system state unchanged
        final_response = client.get("/weight")
        final_count = len(final_response.json())
        assert final_count == initial_count
        
        # Verify system still works for valid requests
        valid_request = {
            "direction": "in",
            "truck": "RECOVERY001",
            "containers": "C001",
            "weight": 5000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=valid_request)
        assert response.status_code == 200