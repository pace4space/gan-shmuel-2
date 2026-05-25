"""Tests for ContainerService business logic."""

import pytest
from unittest.mock import AsyncMock, MagicMock

from src.models.schemas import ContainerWeightData, ContainerWeightInfo
from src.services.container_service import ContainerService, ContainerValidationError, DuplicateContainerError


class TestContainerService:
    """Test cases for ContainerService."""
    
    @pytest.fixture
    def mock_session(self):
        """Mock database session."""
        session = AsyncMock()
        session.commit = AsyncMock()
        session.rollback = AsyncMock()
        return session
    
    @pytest.fixture
    def container_service(self, mock_session):
        """Create ContainerService instance with mocked dependencies."""
        service = ContainerService(mock_session)
        service.container_repo = AsyncMock()
        return service
    
    @pytest.mark.asyncio
    async def test_register_container_success(self, container_service):
        """Test successful container registration."""
        # Arrange
        container_service.container_repo.get_by_id.return_value = None
        
        mock_container = MagicMock()
        mock_container.container_id = "C001"
        mock_container.weight = 50
        mock_container.unit = "kg"
        container_service.container_repo.create.return_value = mock_container
        
        # Act
        result_container, was_updated = await container_service.register_container(
            "C001", 50, "kg"
        )
        
        # Assert
        assert was_updated is False
        assert result_container == mock_container
        container_service.container_repo.create.assert_called_once_with("C001", 50, "kg")
    
    @pytest.mark.asyncio
    async def test_register_container_update_existing(self, container_service):
        """Test updating existing container."""
        # Arrange
        mock_existing = MagicMock()
        container_service.container_repo.get_by_id.return_value = mock_existing
        
        mock_updated = MagicMock()
        container_service.container_repo.update_weight.return_value = mock_updated
        
        # Act
        result_container, was_updated = await container_service.register_container(
            "C001", 55, "kg", allow_update=True
        )
        
        # Assert
        assert was_updated is True
        assert result_container == mock_updated
        container_service.container_repo.update_weight.assert_called_once_with("C001", 55, "kg")
    
    @pytest.mark.asyncio
    async def test_register_container_duplicate_error(self, container_service):
        """Test duplicate container registration error."""
        # Arrange
        mock_existing = MagicMock()
        container_service.container_repo.get_by_id.return_value = mock_existing
        
        # Act & Assert
        with pytest.raises(DuplicateContainerError):
            await container_service.register_container(
                "C001", 50, "kg", allow_update=False
            )
    
    @pytest.mark.asyncio
    async def test_register_container_invalid_id(self, container_service):
        """Test container registration with invalid ID."""
        # Act & Assert
        with pytest.raises(ContainerValidationError):
            await container_service.register_container(
                "C" * 20,  # Too long
                50, "kg"
            )
    
    @pytest.mark.asyncio
    async def test_register_container_invalid_weight(self, container_service):
        """Test container registration with invalid weight."""
        # Act & Assert
        with pytest.raises(ContainerValidationError):
            await container_service.register_container(
                "C001", 200000, "kg"  # Too heavy
            )
    
    @pytest.mark.asyncio
    async def test_batch_register_containers_success(self, container_service):
        """Test successful batch container registration."""
        # Arrange
        containers = [
            ContainerWeightData(id="C001", weight=50, unit="kg"),
            ContainerWeightData(id="C002", weight=60, unit="kg")
        ]
        
        container_service.container_repo.get_by_id.return_value = None
        container_service.container_repo.create = AsyncMock()
        
        # Act
        results = await container_service.batch_register_containers(containers)
        
        # Assert
        assert results["processed"] == 2
        assert results["updated"] == 0
        assert results["skipped"] == 0
        assert len(results["errors"]) == 0
        assert len(results["successful_containers"]) == 2
    
    @pytest.mark.asyncio
    async def test_batch_register_containers_with_updates(self, container_service):
        """Test batch registration with updates."""
        # Arrange
        containers = [
            ContainerWeightData(id="C001", weight=55, unit="kg"),  # Update existing
            ContainerWeightData(id="C002", weight=60, unit="kg")   # New
        ]
        
        # Mock C001 as existing, C002 as new
        def mock_get_by_id(container_id):
            if container_id == "C001":
                return MagicMock()  # Existing
            return None  # New
        
        container_service.container_repo.get_by_id.side_effect = mock_get_by_id
        container_service.container_repo.update_weight = AsyncMock()
        container_service.container_repo.create = AsyncMock()
        
        # Act
        results = await container_service.batch_register_containers(
            containers, allow_updates=True
        )
        
        # Assert
        assert results["processed"] == 1  # C002 created
        assert results["updated"] == 1    # C001 updated
        assert results["skipped"] == 0
        assert len(results["errors"]) == 0
    
    @pytest.mark.asyncio
    async def test_batch_register_containers_skip_duplicates(self, container_service):
        """Test batch registration with skip duplicates."""
        # Arrange
        containers = [
            ContainerWeightData(id="C001", weight=50, unit="kg")
        ]
        
        container_service.container_repo.get_by_id.return_value = MagicMock()  # Existing
        
        # Act
        results = await container_service.batch_register_containers(
            containers, allow_updates=False, skip_duplicates=True
        )
        
        # Assert
        assert results["processed"] == 0
        assert results["updated"] == 0
        assert results["skipped"] == 1
        assert len(results["errors"]) == 0
    
    @pytest.mark.asyncio
    async def test_get_container_weight_existing(self, container_service):
        """Test getting weight for existing container."""
        # Arrange
        mock_container = MagicMock()
        mock_container.container_id = "C001"
        mock_container.weight = 50
        mock_container.unit = "kg"
        container_service.container_repo.get_by_id.return_value = mock_container
        
        # Act
        result = await container_service.get_container_weight("C001")
        
        # Assert
        assert isinstance(result, ContainerWeightInfo)
        assert result.container_id == "C001"
        assert result.weight == 50
        assert result.unit == "kg"
        assert result.is_known is True
    
    @pytest.mark.asyncio
    async def test_get_container_weight_not_found(self, container_service):
        """Test getting weight for non-existent container."""
        # Arrange
        container_service.container_repo.get_by_id.return_value = None
        
        # Act
        result = await container_service.get_container_weight("C999")
        
        # Assert
        assert isinstance(result, ContainerWeightInfo)
        assert result.container_id == "C999"
        assert result.weight is None
        assert result.is_known is False
    
    @pytest.mark.asyncio
    async def test_validate_containers_for_weighing_all_known(self, container_service):
        """Test container validation with all known containers."""
        # Arrange
        container_info = [
            ContainerWeightInfo(container_id="C001", weight=50, unit="kg", is_known=True),
            ContainerWeightInfo(container_id="C002", weight=60, unit="kg", is_known=True)
        ]
        container_service.container_repo.get_container_weight_info.return_value = container_info
        
        # Act
        all_known, known, unknown = await container_service.validate_containers_for_weighing(
            ["C001", "C002"]
        )
        
        # Assert
        assert all_known is True
        assert known == ["C001", "C002"]
        assert unknown == []
    
    @pytest.mark.asyncio
    async def test_validate_containers_for_weighing_some_unknown(self, container_service):
        """Test container validation with some unknown containers."""
        # Arrange
        container_info = [
            ContainerWeightInfo(container_id="C001", weight=50, unit="kg", is_known=True),
            ContainerWeightInfo(container_id="C999", weight=None, unit="kg", is_known=False)
        ]
        container_service.container_repo.get_container_weight_info.return_value = container_info
        
        # Act
        all_known, known, unknown = await container_service.validate_containers_for_weighing(
            ["C001", "C999"]
        )
        
        # Assert
        assert all_known is False
        assert known == ["C001"]
        assert unknown == ["C999"]
    
    @pytest.mark.asyncio
    async def test_get_container_total_tare_success(self, container_service):
        """Test calculating total tare weight."""
        # Arrange
        container_info = [
            ContainerWeightInfo(container_id="C001", weight=50, unit="kg", is_known=True),
            ContainerWeightInfo(container_id="C002", weight=60, unit="kg", is_known=True)
        ]
        container_service.container_repo.get_container_weight_info.return_value = container_info
        
        # Act
        total_tare, unknown = await container_service.get_container_total_tare(
            ["C001", "C002"]
        )
        
        # Assert
        assert total_tare == 110  # 50 + 60
        assert unknown == []
    
    @pytest.mark.asyncio
    async def test_get_container_total_tare_unknown_containers(self, container_service):
        """Test calculating total tare with unknown containers."""
        # Arrange
        container_info = [
            ContainerWeightInfo(container_id="C001", weight=50, unit="kg", is_known=True),
            ContainerWeightInfo(container_id="C999", weight=None, unit="kg", is_known=False)
        ]
        container_service.container_repo.get_container_weight_info.return_value = container_info
        
        # Act
        total_tare, unknown = await container_service.get_container_total_tare(
            ["C001", "C999"]
        )
        
        # Assert
        assert total_tare is None
        assert unknown == ["C999"]
    
    @pytest.mark.asyncio
    async def test_find_unknown_containers(self, container_service):
        """Test finding unknown containers."""
        # Arrange
        unknown_ids = ["C999", "C998"]
        container_service.container_repo.get_unknown_containers.return_value = unknown_ids
        
        # Act
        result = await container_service.find_unknown_containers()
        
        # Assert
        assert result == unknown_ids
        container_service.container_repo.get_unknown_containers.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_container_weight_success(self, container_service):
        """Test updating container weight."""
        # Arrange
        mock_updated = MagicMock()
        container_service.container_repo.update_weight.return_value = mock_updated
        
        # Act
        result = await container_service.update_container_weight("C001", 55, "kg")
        
        # Assert
        assert result == mock_updated
        container_service.container_repo.update_weight.assert_called_once_with("C001", 55, "kg")
    
    @pytest.mark.asyncio
    async def test_update_container_weight_not_found(self, container_service):
        """Test updating non-existent container weight."""
        # Arrange
        container_service.container_repo.update_weight.return_value = None
        
        # Act
        result = await container_service.update_container_weight("C999", 55, "kg")
        
        # Assert
        assert result is None