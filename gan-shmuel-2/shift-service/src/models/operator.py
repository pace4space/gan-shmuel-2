from sqlalchemy import Column, String, Boolean, DateTime, Enum
from sqlalchemy.sql import func
from ..database import Base
import enum


class OperatorRole(str, enum.Enum):
    WEIGHER = "weigher"
    SUPERVISOR = "supervisor"
    ADMIN = "admin"


class Operator(Base):
    __tablename__ = "operators"

    id = Column(String(20), primary_key=True)  # "OP001", "OP002"
    name = Column(String(100), nullable=False)
    role = Column(Enum(OperatorRole), nullable=False, default=OperatorRole.WEIGHER)
    active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self) -> str:
        return f"<Operator(id={self.id}, name={self.name}, role={self.role})>"