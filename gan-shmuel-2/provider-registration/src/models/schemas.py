from pydantic import BaseModel, Field
from typing import List, Optional
import uuid


class CandidateCreate(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=100)
    contact_email: str = Field(..., max_length=255)
    phone: str = Field(..., max_length=20)
    products: List[str] = Field(..., min_length=1)
    truck_count: int = Field(..., ge=1, le=50)
    capacity_tons_per_day: int = Field(..., ge=10, le=1000)
    location: str = Field(..., max_length=50)
    description: Optional[str] = None


class CandidateCreateResponse(BaseModel):
    candidate_id: uuid.UUID
    status: str


class CandidateSummary(BaseModel):
    candidate_id: uuid.UUID
    company_name: str
    contact_email: str
    location: str
    status: str
    products: List[str]
    truck_count: int
    created_at: str


class PaginationInfo(BaseModel):
    total: int
    limit: int
    offset: int


class CandidateListResponse(BaseModel):
    candidates: List[CandidateSummary]
    pagination: PaginationInfo


class ApproveResponse(BaseModel):
    candidate_id: uuid.UUID
    status: str
    provider_id: str


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
