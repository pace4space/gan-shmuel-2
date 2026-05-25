from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import uuid


@dataclass
class Candidate:
    id: uuid.UUID
    company_name: str
    contact_email: str
    phone: str
    products: List[str]
    truck_count: int
    capacity_tons_per_day: int
    location: str
    status: str
    description: Optional[str] = None
    provider_id: Optional[str] = None
    created_at: Optional[datetime] = None
    approved_at: Optional[datetime] = None
