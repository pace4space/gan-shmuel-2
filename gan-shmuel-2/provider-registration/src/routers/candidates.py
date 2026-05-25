import uuid
import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from ..models.schemas import (
    CandidateCreate,
    CandidateCreateResponse,
    CandidateListResponse,
    CandidateSummary,
    PaginationInfo,
    ApproveResponse,
)
from ..models.repositories import CandidateRepository
from ..services.billing_client import billing_client
from ..utils.exceptions import (
    NotFoundError,
    DuplicateError,
    AlreadyApprovedError,
    BillingServiceError,
)
from ..metrics import CANDIDATES_REGISTERED, APPROVALS_TOTAL, BILLING_CLIENT_ERRORS

logger = logging.getLogger(__name__)
router = APIRouter()
candidate_repo = CandidateRepository()


@router.post("/candidates", response_model=CandidateCreateResponse, status_code=201)
async def register_candidate(data: CandidateCreate) -> CandidateCreateResponse:
    try:
        candidate_id = await candidate_repo.create(data.model_dump())
        CANDIDATES_REGISTERED.inc()
        logger.info("Registered candidate %s", candidate_id)
        return CandidateCreateResponse(candidate_id=candidate_id, status="pending")
    except DuplicateError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        logger.error("Error registering candidate: %s", e)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/candidates", response_model=CandidateListResponse)
async def list_candidates(
    status: Optional[str] = Query(
        None, pattern="^(pending|approved|rejected)$"
    ),
    product: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> CandidateListResponse:
    try:
        rows, total = await candidate_repo.list_candidates(
            status=status, product=product, limit=limit, offset=offset
        )
        candidates = [
            CandidateSummary(
                candidate_id=r["id"],
                company_name=r["company_name"],
                contact_email=r["contact_email"],
                location=r["location"],
                status=r["status"],
                products=list(r["products"]),
                truck_count=r["truck_count"],
                created_at=r["created_at"].isoformat(),
            )
            for r in rows
        ]
        return CandidateListResponse(
            candidates=candidates,
            pagination=PaginationInfo(total=total, limit=limit, offset=offset),
        )
    except Exception as e:
        logger.error("Error listing candidates: %s", e)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post(
    "/candidates/{candidate_id}/approve", response_model=ApproveResponse
)
async def approve_candidate(candidate_id: uuid.UUID) -> ApproveResponse:
    try:
        candidate = await candidate_repo.get_by_id(candidate_id)

        if candidate["status"] == "approved":
            raise AlreadyApprovedError(
                f"Candidate {candidate_id} is already approved"
            )

        provider_id = await billing_client.create_provider(
            candidate["company_name"]
        )

        await candidate_repo.approve(candidate_id, provider_id)

        APPROVALS_TOTAL.inc()
        logger.info(
            "Approved candidate %s, billing provider_id=%s",
            candidate_id,
            provider_id,
        )
        return ApproveResponse(
            candidate_id=candidate_id, status="approved", provider_id=provider_id
        )

    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except AlreadyApprovedError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except BillingServiceError as e:
        BILLING_CLIENT_ERRORS.inc()
        logger.error(
            "Billing service failed for candidate %s: %s", candidate_id, e
        )
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        logger.error("Error approving candidate %s: %s", candidate_id, e)
        raise HTTPException(status_code=500, detail="Internal server error")
