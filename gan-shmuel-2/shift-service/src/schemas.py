from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class OperatorRole(str, Enum):
    WEIGHER = "weigher"
    SUPERVISOR = "supervisor"
    ADMIN = "admin"


class ShiftStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"


class ShiftType(str, Enum):
    MORNING = "morning"
    AFTERNOON = "afternoon"
    NIGHT = "night"


class ShiftAction(str, Enum):
    START = "start"
    END = "end"


# Operator Schemas
class OperatorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    role: OperatorRole = OperatorRole.WEIGHER
    active: bool = True


class OperatorCreate(OperatorBase):
    id: str = Field(..., min_length=3, max_length=20, pattern="^[A-Z0-9]+$")


class OperatorResponse(OperatorBase):
    id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Shift Schemas
class ShiftRequest(BaseModel):
    action: ShiftAction
    operator_id: str = Field(..., min_length=3, max_length=20)
    shift_type: Optional[ShiftType] = None
    notes: Optional[str] = Field(None, max_length=500)


class ShiftMetricsResponse(BaseModel):
    transactions_count: int = 0
    total_weight_kg: float = 0
    trucks_processed: int = 0
    errors_count: int = 0
    avg_processing_time_sec: int = 0


class ShiftResponse(BaseModel):
    shift_id: str
    operator_id: str
    operator_name: str
    shift_type: Optional[ShiftType]
    status: ShiftStatus
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_hours: Optional[float] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class CurrentShiftResponse(BaseModel):
    current_shift: Optional[ShiftResponse] = None
    shift_metrics: Optional[ShiftMetricsResponse] = None
    last_activity: Optional[datetime] = None


class HandoffIssue(BaseModel):
    type: str  # "unknown_container", "billing_dispute", etc.
    description: str
    truck: Optional[str] = None
    session_id: Optional[str] = None


class ActiveSession(BaseModel):
    session_id: str
    truck: str
    status: str
    started: str


class HandoffResponse(BaseModel):
    previous_shift: Optional[dict] = None
    current_status: dict
    active_sessions: List[ActiveSession] = []
    system_alerts: List[str] = []
    pending_issues: List[str] = []