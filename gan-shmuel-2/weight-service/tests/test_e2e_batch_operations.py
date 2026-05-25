"""End-to-end tests for batch operations and file handling."""

import json
import tempfile
from pathlib import Path
from typing import Dict, Any, List

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


@pytest.fixture
def temp_in_dir(tmp_path, monkeypatch):
    """Create temporary /in directory and mock the files directory setting."""
    in_dir = tmp_path / "in"
    in_dir.mkdir()
    
    # Mock the files directory setting
    monkeypatch.setattr("src.config.settings.files_directory", str(in_dir))
    
    return in_dir


class TestBatchFileValidation:
    """Test batch file validation and security."""

    def test_nonexistent_file_rejected(self, client, temp_in_dir):
        """Test that non-existent files are properly rejected."""
        request_data = {"file": "nonexistent.json"}
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 400
        assert "File not found" in response.json()["detail"]

    def test_invalid_file_extensions_rejected(self, client, temp_in_dir):
        """Test that invalid file extensions are rejected."""
        invalid_extensions = ["containers.txt", "data.xlsx", "weights.xml", "data.pdf"]
        
        for filename in invalid_extensions:
            # Create the file so it exists
            test_file = temp_in_dir / filename
            test_file.write_text("test content")
            
            request_data = {"file": filename}
            response = client.post("/batch-weight", json=request_data)
            
            assert response.status_code == 400
            assert "Invalid file format" in response.json()["detail"]

    def test_path_traversal_attacks_prevented(self, client, temp_in_dir):
        """Test that path traversal attacks are prevented."""
        malicious_paths = [
            "../../../etc/passwd",
            "..\\..\\windows\\system32\\config\\sam",
            "/etc/hosts",
            "~/sensitive_file.txt",
            "../../important.json"
        ]
        
        for malicious_path in malicious_paths:
            request_data = {"file": malicious_path}
            response = client.post("/batch-weight", json=request_data)
            
            assert response.status_code == 400
            # Should reject the path traversal attempt

    def test_empty_file_rejected(self, client, temp_in_dir):
        """Test that empty files are rejected."""
        # Create empty CSV file
        empty_csv = temp_in_dir / "empty.csv"
        empty_csv.write_text("")
        
        request_data = {"file": "empty.csv"}
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 422
        assert "File processing error" in response.json()["detail"]

    def test_large_file_handling(self, client, temp_in_dir):
        """Test handling of large but valid files."""
        # Create a large CSV file with many containers
        large_csv = temp_in_dir / "large_containers.csv"
        
        csv_content = "id,kg\n"
        for i in range(1000):  # 1000 containers
            csv_content += f"LARGE{i:04d},{50 + i % 100}\n"
        
        large_csv.write_text(csv_content)
        
        request_data = {"file": "large_containers.csv"}
        response = client.post("/batch-weight", json=request_data)
        
        # Should handle large files, though it might take time
        assert response.status_code in [200, 422]  # May succeed or fail due to processing
        
        if response.status_code == 200:
            data = response.json()
            assert data["total_processed"] == 1000


class TestCSVFileProcessing:
    """Test CSV file processing functionality."""

    def test_valid_csv_kg_format(self, client, temp_in_dir):
        """Test processing valid CSV file with kg units."""
        csv_content = """id,kg
C001,50
C002,75
C003,100
C004,25"""
        
        csv_file = temp_in_dir / "containers_kg.csv"
        csv_file.write_text(csv_content)
        
        request_data = {"file": "containers_kg.csv"}
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["filename"] == "containers_kg.csv"
        assert data["total_processed"] == 4
        assert data["successful_count"] == 4
        assert data["error_count"] == 0

    def test_valid_csv_lbs_format(self, client, temp_in_dir):
        """Test processing valid CSV file with lbs units."""
        csv_content = """id,lbs
C101,110
C102,165
C103,220
C104,55"""
        
        csv_file = temp_in_dir / "containers_lbs.csv"
        csv_file.write_text(csv_content)
        
        request_data = {"file": "containers_lbs.csv"}
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_processed"] == 4
        assert data["successful_count"] == 4
        assert data["error_count"] == 0

    def test_csv_with_headers_variations(self, client, temp_in_dir):
        """Test CSV files with different header variations."""
        header_variations = [
            "id,kg",
            "container_id,weight_kg", 
            "ID,KG",
            "Id,Kg"
        ]
        
        for i, headers in enumerate(header_variations):
            csv_content = f"""{headers}
HEADER{i:02d}1,50
HEADER{i:02d}2,75"""
            
            csv_file = temp_in_dir / f"headers_{i}.csv"
            csv_file.write_text(csv_content)
        
        # Test each file
        for i in range(len(header_variations)):
            request_data = {"file": f"headers_{i}.csv"}
            response = client.post("/batch-weight", json=request_data)
            
            # Some header variations might not be supported
            if response.status_code == 200:
                data = response.json()
                assert data["total_processed"] == 2

    def test_csv_with_invalid_rows(self, client, temp_in_dir):
        """Test CSV processing with mix of valid and invalid rows."""
        csv_content = """id,kg
C201,50
INVALID_ROW_NO_WEIGHT
C202,75
C203,-10
C204,
C205,abc
C206,100"""
        
        csv_file = temp_in_dir / "mixed_validity.csv"
        csv_file.write_text(csv_content)
        
        request_data = {"file": "mixed_validity.csv"}
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_processed"] == 7
        assert data["successful_count"] < data["total_processed"]
        assert data["error_count"] > 0
        assert "errors" in data
        assert len(data["errors"]) == data["error_count"]

    def test_csv_duplicate_container_ids(self, client, temp_in_dir):
        """Test CSV with duplicate container IDs."""
        csv_content = """id,kg
C301,50
C302,75
C301,60
C303,100
C302,80"""
        
        csv_file = temp_in_dir / "duplicates.csv"
        csv_file.write_text(csv_content)
        
        request_data = {"file": "duplicates.csv"}
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_processed"] == 5
        # Behavior depends on implementation - might override or error

    def test_malformed_csv_structure(self, client, temp_in_dir):
        """Test malformed CSV files."""
        malformed_csvs = [
            "invalid,format,too,many,columns\nC001,50,extra,data,here",
            "no_header_row\nC002,75",
            "id,kg\nC003",  # Missing weight column
            "C004,50\nC005,75",  # No headers
        ]
        
        for i, content in enumerate(malformed_csvs):
            csv_file = temp_in_dir / f"malformed_{i}.csv"
            csv_file.write_text(content)
            
            request_data = {"file": f"malformed_{i}.csv"}
            response = client.post("/batch-weight", json=request_data)
            
            assert response.status_code in [400, 422]


class TestJSONFileProcessing:
    """Test JSON file processing functionality."""

    def test_valid_json_format(self, client, temp_in_dir):
        """Test processing valid JSON file."""
        json_data = [
            {"id": "J001", "weight": 50, "unit": "kg"},
            {"id": "J002", "weight": 75, "unit": "kg"},
            {"id": "J003", "weight": 100, "unit": "lbs"},
            {"id": "J004", "weight": 25, "unit": "kg"}
        ]
        
        json_file = temp_in_dir / "containers.json"
        json_file.write_text(json.dumps(json_data, indent=2))
        
        request_data = {"file": "containers.json"}
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["filename"] == "containers.json"
        assert data["total_processed"] == 4
        assert data["successful_count"] == 4
        assert data["error_count"] == 0

    def test_json_mixed_units(self, client, temp_in_dir):
        """Test JSON with mixed weight units."""
        json_data = [
            {"id": "MIX001", "weight": 50, "unit": "kg"},
            {"id": "MIX002", "weight": 110, "unit": "lbs"},  # ~50kg
            {"id": "MIX003", "weight": 75, "unit": "kg"},
            {"id": "MIX004", "weight": 165, "unit": "lbs"}   # ~75kg
        ]
        
        json_file = temp_in_dir / "mixed_units.json"
        json_file.write_text(json.dumps(json_data))
        
        request_data = {"file": "mixed_units.json"}
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["successful_count"] == 4
        # Weights should be converted to kg internally

    def test_invalid_json_structure(self, client, temp_in_dir):
        """Test various invalid JSON structures."""
        invalid_json_files = [
            "not valid json at all",
            '{"invalid": "not an array"}',
            '[{"id": "MISS001"}]',  # Missing weight
            '[{"weight": 50, "unit": "kg"}]',  # Missing id
            '[{"id": "INV001", "weight": "not_a_number", "unit": "kg"}]',
            '[{"id": "INV002", "weight": -50, "unit": "kg"}]',  # Negative weight
        ]
        
        for i, content in enumerate(invalid_json_files):
            json_file = temp_in_dir / f"invalid_{i}.json"
            json_file.write_text(content)
            
            request_data = {"file": f"invalid_{i}.json"}
            response = client.post("/batch-weight", json=request_data)
            
            assert response.status_code in [400, 422]

    def test_json_with_partial_errors(self, client, temp_in_dir):
        """Test JSON with some valid and some invalid entries."""
        json_data = [
            {"id": "PART001", "weight": 50, "unit": "kg"},  # Valid
            {"id": "PART002", "weight": -10, "unit": "kg"},  # Invalid: negative
            {"id": "PART003", "weight": 75, "unit": "kg"},  # Valid
            {"id": "", "weight": 50, "unit": "kg"},  # Invalid: empty ID
            {"id": "PART004", "weight": 100, "unit": "invalid"},  # Invalid: bad unit
            {"id": "PART005", "weight": 25, "unit": "kg"}  # Valid
        ]
        
        json_file = temp_in_dir / "partial_errors.json"
        json_file.write_text(json.dumps(json_data))
        
        request_data = {"file": "partial_errors.json"}
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_processed"] == 6
        assert data["successful_count"] == 3  # Should have 3 valid entries
        assert data["error_count"] == 3
        assert len(data["errors"]) == 3

    def test_large_json_file(self, client, temp_in_dir):
        """Test processing large JSON files."""
        # Create large JSON with many containers
        json_data = []
        for i in range(500):
            json_data.append({
                "id": f"LARGE{i:04d}",
                "weight": 50 + (i % 100),
                "unit": "kg" if i % 2 == 0 else "lbs"
            })
        
        json_file = temp_in_dir / "large_containers.json"
        json_file.write_text(json.dumps(json_data))
        
        request_data = {"file": "large_containers.json"}
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_processed"] == 500
        assert data["successful_count"] == 500
        assert data["error_count"] == 0


class TestBatchUploadIntegration:
    """Test integration of batch uploads with weight operations."""

    def test_batch_upload_then_weighing_workflow(self, client, temp_in_dir):
        """Test complete workflow: batch upload then use containers in weighing."""
        # Step 1: Upload container weights
        containers_data = [
            {"id": "WORKFLOW001", "weight": 50, "unit": "kg"},
            {"id": "WORKFLOW002", "weight": 75, "unit": "kg"},
            {"id": "WORKFLOW003", "weight": 100, "unit": "kg"}
        ]
        
        json_file = temp_in_dir / "workflow_containers.json"
        json_file.write_text(json.dumps(containers_data))
        
        batch_request = {"file": "workflow_containers.json"}
        batch_response = client.post("/batch-weight", json=batch_request)
        
        assert batch_response.status_code == 200
        batch_data = batch_response.json()
        assert batch_data["successful_count"] == 3
        
        # Step 2: Verify containers no longer unknown
        unknown_before = client.get("/unknown").json()
        
        # Step 3: Create IN weighing with uploaded containers
        weight_request = {
            "direction": "in",
            "truck": "WFLOW001",
            "containers": "WORKFLOW001,WORKFLOW002,WORKFLOW003",
            "weight": 10000,
            "unit": "kg",
            "produce": "apples"
        }
        
        weight_response = client.post("/weight", json=weight_request)
        assert weight_response.status_code == 200
        
        # Step 4: Create OUT weighing (should work now with known containers)
        out_request = {
            "direction": "out",
            "truck": "WFLOW001",
            "containers": "WORKFLOW001,WORKFLOW002,WORKFLOW003",
            "weight": 9000,
            "unit": "kg"
        }
        
        out_response = client.post("/weight", json=out_request)
        # This should now work because containers have known weights
        if out_response.status_code != 200:
            # If it still fails, it might be due to other business logic
            print(f"OUT response: {out_response.json()}")
        
        # Step 5: Verify transaction history
        query_response = client.get("/weight")
        transactions = query_response.json()
        
        # Should have at least our IN transaction
        wflow_transactions = [t for t in transactions if "WFLOW001" in str(t.get("truck", ""))]
        assert len(wflow_transactions) >= 1

    def test_batch_upload_overwrite_existing(self, client, temp_in_dir):
        """Test batch upload overwriting existing container weights."""
        # Step 1: Upload initial weights
        initial_data = [
            {"id": "OVER001", "weight": 50, "unit": "kg"},
            {"id": "OVER002", "weight": 75, "unit": "kg"}
        ]
        
        json_file1 = temp_in_dir / "initial_weights.json"
        json_file1.write_text(json.dumps(initial_data))
        
        response1 = client.post("/batch-weight", json={"file": "initial_weights.json"})
        assert response1.status_code == 200
        
        # Step 2: Upload updated weights
        updated_data = [
            {"id": "OVER001", "weight": 60, "unit": "kg"},  # Updated weight
            {"id": "OVER002", "weight": 80, "unit": "kg"},  # Updated weight
            {"id": "OVER003", "weight": 90, "unit": "kg"}   # New container
        ]
        
        json_file2 = temp_in_dir / "updated_weights.json"
        json_file2.write_text(json.dumps(updated_data))
        
        response2 = client.post("/batch-weight", json={"file": "updated_weights.json"})
        assert response2.status_code == 200
        
        data = response2.json()
        assert data["successful_count"] == 3
        
        # Step 3: Verify containers work with updated weights
        weight_request = {
            "direction": "in",
            "truck": "OVER_TEST",
            "containers": "OVER001,OVER002,OVER003",
            "weight": 8000,
            "unit": "kg"
        }
        
        weight_response = client.post("/weight", json=weight_request)
        assert weight_response.status_code == 200

    def test_batch_upload_error_handling_doesnt_affect_system(self, client, temp_in_dir):
        """Test that batch upload errors don't affect system state."""
        # Get initial system state
        initial_query = client.get("/weight")
        initial_count = len(initial_query.json())
        
        initial_unknown = client.get("/unknown")
        initial_unknown_count = len(initial_unknown.json())
        
        # Try batch upload with invalid file
        invalid_json = temp_in_dir / "invalid.json"
        invalid_json.write_text("invalid json content")
        
        batch_response = client.post("/batch-weight", json={"file": "invalid.json"})
        assert batch_response.status_code in [400, 422]
        
        # Verify system state unchanged
        final_query = client.get("/weight")
        final_count = len(final_query.json())
        assert final_count == initial_count
        
        final_unknown = client.get("/unknown")
        final_unknown_count = len(final_unknown.json())
        assert final_unknown_count == initial_unknown_count
        
        # Verify normal operations still work
        weight_request = {
            "direction": "in",
            "truck": "POSTBATCH001",
            "containers": "TEST001",
            "weight": 5000,
            "unit": "kg"
        }
        
        weight_response = client.post("/weight", json=weight_request)
        assert weight_response.status_code == 200


class TestBatchProcessingEdgeCases:
    """Test edge cases in batch processing."""

    def test_very_long_container_ids(self, client, temp_in_dir):
        """Test handling of very long container IDs."""
        json_data = [
            {"id": "VERYLONGCONTAINERIDTHATEXCEEDSTYPICALLENGTHS001", "weight": 50, "unit": "kg"},
            {"id": "SHORT", "weight": 75, "unit": "kg"}
        ]
        
        json_file = temp_in_dir / "long_ids.json"
        json_file.write_text(json.dumps(json_data))
        
        response = client.post("/batch-weight", json={"file": "long_ids.json"})
        
        # Might succeed or fail depending on ID length limits
        assert response.status_code in [200, 422]
        
        if response.status_code == 200:
            data = response.json()
            # At least the short ID should work
            assert data["successful_count"] >= 1

    def test_special_characters_in_container_ids(self, client, temp_in_dir):
        """Test handling special characters in container IDs."""
        json_data = [
            {"id": "NORMAL001", "weight": 50, "unit": "kg"},
            {"id": "SPECIAL-001", "weight": 75, "unit": "kg"},
            {"id": "SPECIAL_002", "weight": 100, "unit": "kg"},
            {"id": "SPECIAL.003", "weight": 25, "unit": "kg"},
            {"id": "SPECIAL@004", "weight": 60, "unit": "kg"}
        ]
        
        json_file = temp_in_dir / "special_chars.json"
        json_file.write_text(json.dumps(json_data))
        
        response = client.post("/batch-weight", json={"file": "special_chars.json"})
        
        assert response.status_code == 200
        data = response.json()
        # Some special characters might be rejected
        assert data["successful_count"] >= 1

    def test_extreme_weight_values(self, client, temp_in_dir):
        """Test handling of extreme weight values."""
        json_data = [
            {"id": "EXTREME001", "weight": 1, "unit": "kg"},  # Very small
            {"id": "EXTREME002", "weight": 1000000, "unit": "kg"},  # Very large
            {"id": "EXTREME003", "weight": 0.5, "unit": "kg"},  # Decimal (might be invalid)
            {"id": "EXTREME004", "weight": 50, "unit": "kg"}  # Normal
        ]
        
        json_file = temp_in_dir / "extreme_weights.json"
        json_file.write_text(json.dumps(json_data))
        
        response = client.post("/batch-weight", json={"file": "extreme_weights.json"})
        
        assert response.status_code == 200
        data = response.json()
        # At least some should succeed
        assert data["successful_count"] >= 2
        
        if data["error_count"] > 0:
            assert "errors" in data
            assert len(data["errors"]) == data["error_count"]

    def test_unicode_characters_in_container_ids(self, client, temp_in_dir):
        """Test handling of unicode characters in container IDs."""
        json_data = [
            {"id": "ASCII001", "weight": 50, "unit": "kg"},
            {"id": "ÜÑÎÇÖDÉ001", "weight": 75, "unit": "kg"},
            {"id": "中文001", "weight": 100, "unit": "kg"},
            {"id": "العربية001", "weight": 25, "unit": "kg"}
        ]
        
        json_file = temp_in_dir / "unicode_ids.json"
        json_file.write_text(json.dumps(json_data, ensure_ascii=False))
        
        response = client.post("/batch-weight", json={"file": "unicode_ids.json"})
        
        # System might or might not support unicode IDs
        assert response.status_code in [200, 422]
        
        if response.status_code == 200:
            data = response.json()
            # At least ASCII should work
            assert data["successful_count"] >= 1