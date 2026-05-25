"""Tests for batch upload API endpoints."""

import json
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


@pytest.fixture
def temp_in_dir(tmp_path):
    """Create temporary /in directory."""
    in_dir = tmp_path / "in"
    in_dir.mkdir()
    return in_dir


class TestBatchWeightEndpoint:
    """Test batch weight upload endpoint."""

    def test_upload_csv_file_success(self, client, temp_in_dir, monkeypatch):
        """Test successful CSV file upload."""
        # Create test CSV file
        csv_content = "id,kg\nC001,50\nC002,75\nC003,60\n"
        csv_file = temp_in_dir / "containers.csv"
        csv_file.write_text(csv_content)
        
        # Mock the /in directory path
        monkeypatch.setattr("src.config.settings.files_directory", str(temp_in_dir))
        
        request_data = {
            "filename": "containers.csv"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["filename"] == "containers.csv"
        assert data["total_processed"] == 3
        assert data["successful_count"] == 3
        assert data["error_count"] == 0

    def test_upload_json_file_success(self, client, temp_in_dir, monkeypatch):
        """Test successful JSON file upload."""
        # Create test JSON file
        json_data = [
            {"id": "C001", "weight": 50, "unit": "kg"},
            {"id": "C002", "weight": 75, "unit": "kg"},
            {"id": "C003", "weight": 60, "unit": "kg"}
        ]
        json_file = temp_in_dir / "containers.json"
        json_file.write_text(json.dumps(json_data))
        
        # Mock the /in directory path
        monkeypatch.setattr("src.config.settings.files_directory", str(temp_in_dir))
        
        request_data = {
            "filename": "containers.json"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["filename"] == "containers.json"
        assert data["total_processed"] == 3
        assert data["successful_count"] == 3
        assert data["error_count"] == 0

    def test_upload_csv_with_lbs_unit(self, client, temp_in_dir, monkeypatch):
        """Test CSV file with lbs unit."""
        # Create test CSV file with lbs
        csv_content = "id,lbs\nC001,110\nC002,165\nC003,132\n"
        csv_file = temp_in_dir / "containers_lbs.csv"
        csv_file.write_text(csv_content)
        
        # Mock the /in directory path
        monkeypatch.setattr("src.config.settings.files_directory", str(temp_in_dir))
        
        request_data = {
            "filename": "containers_lbs.csv"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["successful_count"] == 3
        # Weights should be converted to kg

    def test_upload_file_not_found(self, client):
        """Test file not found error."""
        request_data = {
            "filename": "nonexistent.csv"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 400
        assert "File not found" in response.json()["detail"]

    def test_upload_invalid_csv_format(self, client, temp_in_dir, monkeypatch):
        """Test invalid CSV format handling."""
        # Create invalid CSV file
        csv_content = "invalid,format\nC001\nC002,50,extra\n"
        csv_file = temp_in_dir / "invalid.csv"
        csv_file.write_text(csv_content)
        
        # Mock the /in directory path
        monkeypatch.setattr("src.config.settings.files_directory", str(temp_in_dir))
        
        request_data = {
            "filename": "invalid.csv"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 422
        assert "File processing error" in response.json()["detail"]

    def test_upload_invalid_json_format(self, client, temp_in_dir, monkeypatch):
        """Test invalid JSON format handling."""
        # Create invalid JSON file
        json_content = "invalid json content"
        json_file = temp_in_dir / "invalid.json"
        json_file.write_text(json_content)
        
        # Mock the /in directory path
        monkeypatch.setattr("src.config.settings.files_directory", str(temp_in_dir))
        
        request_data = {
            "filename": "invalid.json"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 422
        assert "File processing error" in response.json()["detail"]

    def test_upload_mixed_valid_invalid_rows(self, client, temp_in_dir, monkeypatch):
        """Test file with mix of valid and invalid rows."""
        # Create CSV with some invalid rows
        csv_content = "id,kg\nC001,50\nINVALID_ROW\nC002,75\nC003,-10\nC004,60\n"
        csv_file = temp_in_dir / "mixed.csv"
        csv_file.write_text(csv_content)
        
        # Mock the /in directory path
        monkeypatch.setattr("src.config.settings.files_directory", str(temp_in_dir))
        
        request_data = {
            "filename": "mixed.csv"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_processed"] == 5
        assert data["successful_count"] < data["total_processed"]
        assert data["error_count"] > 0
        assert "errors" in data
        assert len(data["errors"]) == data["error_count"]

    def test_upload_unsupported_file_extension(self, client, temp_in_dir, monkeypatch):
        """Test unsupported file extension."""
        # Create file with unsupported extension
        txt_content = "C001,50\nC002,75\n"
        txt_file = temp_in_dir / "containers.txt"
        txt_file.write_text(txt_content)
        
        # Mock the /in directory path
        monkeypatch.setattr("src.config.settings.files_directory", str(temp_in_dir))
        
        request_data = {
            "filename": "containers.txt"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 400
        assert "Invalid file format" in response.json()["detail"]

    def test_upload_path_traversal_security(self, client):
        """Test path traversal security."""
        request_data = {
            "filename": "../../../etc/passwd"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 400
        # Should reject path traversal attempts

    def test_upload_empty_file(self, client, temp_in_dir, monkeypatch):
        """Test empty file handling."""
        # Create empty file
        empty_file = temp_in_dir / "empty.csv"
        empty_file.write_text("")
        
        # Mock the /in directory path
        monkeypatch.setattr("src.config.settings.files_directory", str(temp_in_dir))
        
        request_data = {
            "filename": "empty.csv"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 422
        assert "File processing error" in response.json()["detail"]

    def test_upload_duplicate_container_ids(self, client, temp_in_dir, monkeypatch):
        """Test handling of duplicate container IDs in file."""
        # Create CSV with duplicate IDs
        csv_content = "id,kg\nC001,50\nC002,75\nC001,60\n"
        csv_file = temp_in_dir / "duplicates.csv"
        csv_file.write_text(csv_content)
        
        # Mock the /in directory path
        monkeypatch.setattr("src.config.settings.files_directory", str(temp_in_dir))
        
        request_data = {
            "filename": "duplicates.csv"
        }
        
        response = client.post("/batch-weight", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        # Should handle duplicates appropriately (last one wins or error)
        assert data["total_processed"] == 3