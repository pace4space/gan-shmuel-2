"""Tests for the candidate approval endpoint."""

import pytest
from unittest.mock import AsyncMock, patch

from src.utils.exceptions import BillingServiceError, NotFoundError
from tests.conftest import FAKE_CANDIDATE, FAKE_ID


APPROVED_CANDIDATE = {**FAKE_CANDIDATE, "status": "approved", "provider_id": "10001"}
MISSING_ID = "00000000-0000-0000-0000-000000000000"


class TestApproveCandidate:
    """POST /candidates/{id}/approve"""

    def test_approve_pending_returns_200(self, client):
        """Approving a pending candidate should return 200."""
        with patch("src.models.repositories.CandidateRepository.get_by_id",
                   new_callable=AsyncMock, return_value=dict(FAKE_CANDIDATE)), \
             patch("src.models.repositories.CandidateRepository.approve",
                   new_callable=AsyncMock), \
             patch("src.services.billing_client.billing_client.create_provider",
                   new_callable=AsyncMock, return_value="10001"):
            response = client.post(f"/candidates/{FAKE_ID}/approve")
        assert response.status_code == 200

    def test_approve_returns_provider_id(self, client):
        """Approval response should include the billing provider_id."""
        with patch("src.models.repositories.CandidateRepository.get_by_id",
                   new_callable=AsyncMock, return_value=dict(FAKE_CANDIDATE)), \
             patch("src.models.repositories.CandidateRepository.approve",
                   new_callable=AsyncMock), \
             patch("src.services.billing_client.billing_client.create_provider",
                   new_callable=AsyncMock, return_value="10001"):
            data = client.post(f"/candidates/{FAKE_ID}/approve").json()
        assert data["status"] == "approved"
        assert data["provider_id"] == "10001"

    def test_approve_already_approved_returns_409(self, client):
        """Attempting to approve an already-approved candidate should return 409."""
        with patch("src.models.repositories.CandidateRepository.get_by_id",
                   new_callable=AsyncMock, return_value=dict(APPROVED_CANDIDATE)):
            response = client.post(f"/candidates/{FAKE_ID}/approve")
        assert response.status_code == 409

    def test_approve_not_found_returns_404(self, client):
        """Non-existent candidate UUID should return 404."""
        with patch("src.models.repositories.CandidateRepository.get_by_id",
                   new_callable=AsyncMock,
                   side_effect=NotFoundError(f"Candidate {MISSING_ID} not found")):
            response = client.post(f"/candidates/{MISSING_ID}/approve")
        assert response.status_code == 404

    def test_approve_billing_failure_returns_502(self, client):
        """If billing service fails, should return 502."""
        with patch("src.models.repositories.CandidateRepository.get_by_id",
                   new_callable=AsyncMock, return_value=dict(FAKE_CANDIDATE)), \
             patch("src.services.billing_client.billing_client.create_provider",
                   new_callable=AsyncMock,
                   side_effect=BillingServiceError("Billing service timed out")):
            response = client.post(f"/candidates/{FAKE_ID}/approve")
        assert response.status_code == 502
