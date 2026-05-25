import datetime
import uuid

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch


FAKE_ID = uuid.UUID("12345678-1234-5678-1234-567812345678")

FAKE_CANDIDATE = {
    "id": FAKE_ID,
    "company_name": "Test Fruits Ltd",
    "contact_email": "test@fruits.com",
    "phone": "050-1234567",
    "location": "Tel Aviv",
    "status": "pending",
    "products": ["apples", "oranges"],
    "truck_count": 5,
    "capacity_tons_per_day": 100,
    "description": None,
    "provider_id": None,
    "created_at": datetime.datetime(2025, 1, 1, 12, 0, 0),
    "approved_at": None,
}

VALID_PAYLOAD = {
    "company_name": "Test Fruits Ltd",
    "contact_email": "test@fruits.com",
    "phone": "050-1234567",
    "products": ["apples"],
    "truck_count": 5,
    "capacity_tons_per_day": 100,
    "location": "Tel Aviv",
}


@pytest.fixture
def client():
    """Test client that bypasses asyncpg pool initialization."""
    with patch("src.main.initialize_pool", new_callable=AsyncMock), \
         patch("src.main.close_pool", new_callable=AsyncMock):
        from src.main import app
        with TestClient(app) as c:
            yield c
