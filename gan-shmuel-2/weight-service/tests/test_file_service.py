"""Tests for FileService business logic."""

import os
import tempfile
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from src.models.schemas import BatchUploadResponse, ContainerWeightData
from src.services.file_service import FileService, FileProcessingError, FileValidationError


class TestFileService:
    """Test cases for FileService."""
    
    @pytest.fixture
    def mock_session(self):
        """Mock database session."""
        session = AsyncMock()
        session.commit = AsyncMock()
        session.rollback = AsyncMock()
        return session
    
    @pytest.fixture
    def temp_upload_dir(self):
        """Create temporary upload directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def file_service(self, mock_session, temp_upload_dir):
        """Create FileService instance with mocked dependencies."""
        service = FileService(mock_session, temp_upload_dir)
        service.container_service = AsyncMock()
        return service
    
    def create_test_csv(self, temp_dir: str, filename: str, content: str) -> str:
        """Create a test CSV file."""
        file_path = os.path.join(temp_dir, filename)
        with open(file_path, 'w') as f:
            f.write(content)
        return file_path
    
    def create_test_json(self, temp_dir: str, filename: str, content: str) -> str:
        """Create a test JSON file."""
        file_path = os.path.join(temp_dir, filename)
        with open(file_path, 'w') as f:
            f.write(content)
        return file_path
    
    @pytest.mark.asyncio
    async def test_process_batch_csv_file_success(self, file_service, temp_upload_dir):
        """Test successful CSV file processing."""
        # Arrange
        csv_content = "id,weight,unit\nC001,50,kg\nC002,110,lbs\n"
        self.create_test_csv(temp_upload_dir, "test.csv", csv_content)
        
        # Mock successful batch processing
        mock_results = {
            "processed": 2,
            "updated": 0,
            "skipped": 0,
            "errors": [],
            "successful_containers": ["C001", "C002"],
            "failed_containers": []
        }
        file_service.container_service.batch_register_containers.return_value = mock_results
        
        # Act
        response = await file_service.process_batch_file("test.csv")
        
        # Assert
        assert isinstance(response, BatchUploadResponse)
        assert response.processed_count == 2
        assert response.skipped_count == 0
        assert len(response.errors) == 0
        assert "Successfully processed 2 containers" in response.message
    
    @pytest.mark.asyncio
    async def test_process_batch_csv_file_two_columns(self, file_service, temp_upload_dir):
        """Test CSV processing with two columns (id,weight)."""
        # Arrange
        csv_content = "C001,50\nC002,600\n"  # Second weight suggests lbs
        self.create_test_csv(temp_upload_dir, "test.csv", csv_content)
        
        mock_results = {
            "processed": 2,
            "updated": 0,
            "skipped": 0,
            "errors": [],
            "successful_containers": ["C001", "C002"],
            "failed_containers": []
        }
        file_service.container_service.batch_register_containers.return_value = mock_results
        
        # Act
        response = await file_service.process_batch_file("test.csv")
        
        # Assert
        assert response.processed_count == 2
        # Verify the batch_register_containers was called with parsed data
        call_args = file_service.container_service.batch_register_containers.call_args[0][0]
        assert len(call_args) == 2
        assert call_args[0].id == "C001"
        assert call_args[1].id == "C002"
    
    @pytest.mark.asyncio
    async def test_process_batch_json_file_success(self, file_service, temp_upload_dir):
        """Test successful JSON file processing."""
        # Arrange
        json_content = '[{"id":"C001","weight":50,"unit":"kg"},{"id":"C002","weight":110,"unit":"lbs"}]'
        self.create_test_json(temp_upload_dir, "test.json", json_content)
        
        mock_results = {
            "processed": 2,
            "updated": 0,
            "skipped": 0,
            "errors": [],
            "successful_containers": ["C001", "C002"],
            "failed_containers": []
        }
        file_service.container_service.batch_register_containers.return_value = mock_results
        
        # Act
        response = await file_service.process_batch_file("test.json")
        
        # Assert
        assert response.processed_count == 2
        assert len(response.errors) == 0
    
    @pytest.mark.asyncio
    async def test_process_batch_file_with_errors(self, file_service, temp_upload_dir):
        """Test file processing with some errors."""
        # Arrange
        csv_content = "C001,50,kg\nC002,invalid_weight,kg\n"
        self.create_test_csv(temp_upload_dir, "test.csv", csv_content)
        
        mock_results = {
            "processed": 1,
            "updated": 0,
            "skipped": 0,
            "errors": ["Container C002: Invalid weight 'invalid_weight'"],
            "successful_containers": ["C001"],
            "failed_containers": ["C002"]
        }
        file_service.container_service.batch_register_containers.return_value = mock_results
        
        # Act
        response = await file_service.process_batch_file("test.csv")
        
        # Assert
        assert response.processed_count == 1
        assert len(response.errors) == 1
        assert "with 1 errors" in response.message
    
    @pytest.mark.asyncio
    async def test_process_batch_file_not_found(self, file_service):
        """Test processing non-existent file."""
        # Act & Assert
        with pytest.raises(FileProcessingError):
            await file_service.process_batch_file("nonexistent.csv")
    
    @pytest.mark.asyncio
    async def test_process_batch_file_invalid_extension(self, file_service, temp_upload_dir):
        """Test processing file with invalid extension."""
        # Arrange
        self.create_test_csv(temp_upload_dir, "test.txt", "some content")
        
        # Act & Assert
        with pytest.raises(FileValidationError):
            await file_service.process_batch_file("test.txt")
    
    @pytest.mark.asyncio
    async def test_parse_csv_file_with_headers(self, file_service, temp_upload_dir):
        """Test CSV parsing with headers."""
        # Arrange
        csv_content = "container_id,weight,unit\nC001,50,kg\nC002,110,lbs\n"
        file_path = self.create_test_csv(temp_upload_dir, "test.csv", csv_content)
        
        # Act
        containers = await file_service._parse_csv_file(file_path)
        
        # Assert
        assert len(containers) == 2
        assert containers[0].id == "C001"
        assert containers[0].weight == 50
        assert containers[0].unit == "kg"
        assert containers[1].id == "C002"
        assert containers[1].weight == 110
        assert containers[1].unit == "lbs"
    
    @pytest.mark.asyncio
    async def test_parse_csv_file_skip_empty_rows(self, file_service, temp_upload_dir):
        """Test CSV parsing skips empty rows."""
        # Arrange
        csv_content = "C001,50,kg\n\n,,,\nC002,60,kg\n"
        file_path = self.create_test_csv(temp_upload_dir, "test.csv", csv_content)
        
        # Act
        containers = await file_service._parse_csv_file(file_path)
        
        # Assert
        assert len(containers) == 2
        assert containers[0].id == "C001"
        assert containers[1].id == "C002"
    
    @pytest.mark.asyncio
    async def test_parse_json_file_success(self, file_service, temp_upload_dir):
        """Test JSON parsing success."""
        # Arrange
        json_content = '[{"id":"C001","weight":50,"unit":"kg"}]'
        file_path = self.create_test_json(temp_upload_dir, "test.json", json_content)
        
        # Act
        containers = await file_service._parse_json_file(file_path)
        
        # Assert
        assert len(containers) == 1
        assert containers[0].id == "C001"
        assert containers[0].weight == 50
        assert containers[0].unit == "kg"
    
    @pytest.mark.asyncio
    async def test_parse_json_file_default_unit(self, file_service, temp_upload_dir):
        """Test JSON parsing with default unit."""
        # Arrange
        json_content = '[{"id":"C001","weight":50}]'  # No unit specified
        file_path = self.create_test_json(temp_upload_dir, "test.json", json_content)
        
        # Act
        containers = await file_service._parse_json_file(file_path)
        
        # Assert
        assert len(containers) == 1
        assert containers[0].unit == "kg"  # Default unit
    
    @pytest.mark.asyncio
    async def test_parse_json_file_invalid_format(self, file_service, temp_upload_dir):
        """Test JSON parsing with invalid format."""
        # Arrange
        json_content = '{"not": "an array"}'
        file_path = self.create_test_json(temp_upload_dir, "test.json", json_content)
        
        # Act & Assert
        with pytest.raises(FileProcessingError):
            await file_service._parse_json_file(file_path)
    
    @pytest.mark.asyncio
    async def test_validate_file_format_success(self, file_service, temp_upload_dir):
        """Test file format validation success."""
        # Arrange
        file_path = self.create_test_csv(temp_upload_dir, "test.csv", "content")
        
        # Act - should not raise exception
        file_service._validate_file_format(file_path)
    
    @pytest.mark.asyncio
    async def test_validate_file_format_not_found(self, file_service, temp_upload_dir):
        """Test file format validation with non-existent file."""
        # Arrange
        file_path = os.path.join(temp_upload_dir, "nonexistent.csv")
        
        # Act & Assert
        with pytest.raises(FileValidationError):
            file_service._validate_file_format(file_path)
    
    @pytest.mark.asyncio
    async def test_validate_file_format_too_large(self, file_service, temp_upload_dir):
        """Test file format validation with oversized file."""
        # Arrange
        file_path = self.create_test_csv(temp_upload_dir, "large.csv", "x" * (11 * 1024 * 1024))  # 11MB
        
        # Act & Assert
        with pytest.raises(FileValidationError, match="File too large"):
            file_service._validate_file_format(file_path)
    
    @pytest.mark.asyncio
    async def test_validate_file_content_csv(self, file_service, temp_upload_dir):
        """Test file content validation for CSV."""
        # Arrange
        csv_content = "C001,50,kg\nC002,60,kg\n"
        self.create_test_csv(temp_upload_dir, "test.csv", csv_content)
        
        # Act
        result = await file_service.validate_file_content("test.csv")
        
        # Assert
        assert result["valid"] is True
        assert result["container_count"] == 2
        assert len(result["containers"]) == 2  # Preview
    
    @pytest.mark.asyncio
    async def test_validate_file_content_invalid(self, file_service, temp_upload_dir):
        """Test file content validation for invalid file."""
        # Arrange
        self.create_test_csv(temp_upload_dir, "invalid.txt", "content")
        
        # Act
        result = await file_service.validate_file_content("invalid.txt")
        
        # Assert
        assert result["valid"] is False
        assert "error" in result
        assert result["container_count"] == 0
    
    @pytest.mark.asyncio
    async def test_get_supported_formats(self, file_service):
        """Test getting supported formats information."""
        # Act
        formats = await file_service.get_supported_formats()
        
        # Assert
        assert "csv" in formats
        assert "json" in formats
        assert "limits" in formats
        assert formats["limits"]["max_file_size"] == "10MB"
        assert "kg" in formats["limits"]["supported_units"]
        assert "lbs" in formats["limits"]["supported_units"]
    
    @pytest.mark.asyncio
    async def test_cleanup_uploaded_file(self, file_service, temp_upload_dir):
        """Test file cleanup after processing."""
        # Arrange
        file_path = self.create_test_csv(temp_upload_dir, "test.csv", "content")
        
        # Act
        result = file_service.cleanup_uploaded_file("test.csv")
        
        # Assert
        assert result is True
        assert not os.path.exists(file_path)
    
    @pytest.mark.asyncio
    async def test_cleanup_uploaded_file_not_found(self, file_service):
        """Test file cleanup with non-existent file."""
        # Act
        result = file_service.cleanup_uploaded_file("nonexistent.csv")
        
        # Assert
        assert result is False