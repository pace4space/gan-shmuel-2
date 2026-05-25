"""Tests for candidate registration and listing endpoints."""

import pytest
from unittest.mock import AsyncMock, patch

from src.utils.exceptions import DuplicateError
from tests.conftest import FAKE_CANDIDATE, FAKE_ID, VALID_PAYLOAD


class TestRegisterCandidate:
    """POST /candidates"""

    def test_register_returns_201(self, client):
        """Valid payload should create a candidate and return 201."""
        with patch("src.models.repositories.CandidateRepository.create",
                   new_callable=AsyncMock, return_value=FAKE_ID):
            response = client.post("/candidates", json=VALID_PAYLOAD)
        assert response.status_code == 201

    def test_register_returns_candidate_id_and_status(self, client):
        """Response body should contain candidate_id UUID and status='pending'."""
        with patch("src.models.repositories.CandidateRepository.create",
                   new_callable=AsyncMock, return_value=FAKE_ID):
            data = client.post("/candidates", json=VALID_PAYLOAD).json()
        assert data["status"] == "pending"
        assert "candidate_id" in data

    def test_register_missing_required_field_returns_422(self, client):
        """Omitting a required field should return 422 validation error."""
        payload = {k: v for k, v in VALID_PAYLOAD.items() if k != "company_name"}
        response = client.post("/candidates", json=payload)
        assert response.status_code == 422

    def test_register_invalid_truck_count_returns_422(self, client):
        """truck_count=0 violates ge=1 constraint — rejected before DB."""
        payload = {**VALID_PAYLOAD, "truck_count": 0}
        response = client.post("/candidates", json=payload)
        assert response.status_code == 422

    def test_register_duplicate_email_returns_409(self, client):
        """Duplicate contact_email should return 409."""
        with patch("src.models.repositories.CandidateRepository.create",
                   new_callable=AsyncMock,
                   side_effect=DuplicateError("Email already exists")):
            response = client.post("/candidates", json=VALID_PAYLOAD)
        assert response.status_code == 409


class TestListCandidates:
    """GET /candidates"""

    def test_list_returns_200(self, client):
        """Should return 200 with candidates and pagination."""
        with patch("src.models.repositories.CandidateRepository.list_candidates",
                   new_callable=AsyncMock, return_value=([FAKE_CANDIDATE], 1)):
            response = client.get("/candidates")
        assert response.status_code == 200

    def test_list_response_structure(self, client):
        """Response must include candidates list and pagination object."""
        with patch("src.models.repositories.CandidateRepository.list_candidates",
                   new_callable=AsyncMock, return_value=([FAKE_CANDIDATE], 1)):
            data = client.get("/candidates").json()
        assert "candidates" in data
        assert "pagination" in data
        assert "total" in data["pagination"]
        assert "limit" in data["pagination"]
        assert "offset" in data["pagination"]

    def test_list_empty_returns_zero_total(self, client):
        """Empty table should return total=0 and empty candidates list."""
        with patch("src.models.repositories.CandidateRepository.list_candidates",
                   new_callable=AsyncMock, return_value=([], 0)):
            data = client.get("/candidates").json()
        assert data["pagination"]["total"] == 0
        assert data["candidates"] == []

    def test_list_status_filter_passes_through(self, client):
        """Valid status filter should be accepted (200)."""
        with patch("src.models.repositories.CandidateRepository.list_candidates",
                   new_callable=AsyncMock, return_value=([FAKE_CANDIDATE], 1)):
            response = client.get("/candidates?status=pending")
        assert response.status_code == 200

    def test_list_invalid_status_returns_422(self, client):
        """Invalid status value should return 422 without hitting the DB."""
        response = client.get("/candidates?status=unknown")
        assert response.status_code == 422

    def test_list_product_filter_passes_through(self, client):
        """Product filter should be accepted (200)."""
        with patch("src.models.repositories.CandidateRepository.list_candidates",
                   new_callable=AsyncMock, return_value=([FAKE_CANDIDATE], 1)):
            response = client.get("/candidates?product=apples")
        assert response.status_code == 200
