from sqlalchemy import Column, String, DateTime, Enum, Text, Integer, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base
import enum
import uuid


class ShiftStatus(str, enum.Enum):
    ACTIVE = "active"
    COMPLETED = "completed"


class ShiftType(str, enum.Enum):
    MORNING = "morning"
    AFTERNOON = "afternoon"
    NIGHT = "night"


class Shift(Base):
    __tablename__ = "shifts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    operator_id = Column(String(20), ForeignKey("operators.id"), nullable=False)
    shift_type = Column(Enum(ShiftType), nullable=True)
    start_time = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    end_time = Column(DateTime(timezone=True), nullable=True)
    status = Column(Enum(ShiftStatus), default=ShiftStatus.ACTIVE, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    operator = relationship("Operator", backref="shifts")

    def __repr__(self) -> str:
        return f"<Shift(id={self.id}, operator_id={self.operator_id}, status={self.status})>"


class ShiftMetrics(Base):
    __tablename__ = "shift_metrics"

    shift_id = Column(String(36), ForeignKey("shifts.id"), primary_key=True)
    transactions_count = Column(Integer, default=0, nullable=False)
    total_weight_kg = Column(Numeric(10, 2), default=0, nullable=False)
    trucks_processed = Column(Integer, default=0, nullable=False)
    errors_count = Column(Integer, default=0, nullable=False)
    avg_processing_time_sec = Column(Integer, default=0, nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Relationship
    shift = relationship("Shift", backref="metrics")

    def __repr__(self) -> str:
        return f"<ShiftMetrics(shift_id={self.shift_id}, transactions={self.transactions_count})>"