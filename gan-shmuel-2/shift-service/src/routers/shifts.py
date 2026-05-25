from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional
from datetime import datetime, timedelta
from ..database import get_db, get_redis
from ..models import Shift, ShiftMetrics, Operator, ShiftStatus
from ..schemas import (
    ShiftRequest,
    ShiftResponse,
    CurrentShiftResponse,
    HandoffResponse,
    ActiveSession,
    ShiftMetricsResponse
)
from ..services.metrics import MetricsService
from ..metrics import SHIFTS_STARTED, SHIFTS_ENDED, ACTIVE_SHIFT, CURRENT_TRANSACTIONS, CURRENT_WEIGHT_KG, CURRENT_TRUCKS

router = APIRouter()
metrics_service = MetricsService()


@router.post("/", response_model=ShiftResponse)
async def manage_shift(
    request: ShiftRequest,
    db: Session = Depends(get_db),
    redis = Depends(get_redis)
):
    """Start or end a shift"""
    # Verify operator exists
    operator = db.query(Operator).filter(
        Operator.id == request.operator_id,
        Operator.active == True
    ).first()
    
    if not operator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Active operator {request.operator_id} not found"
        )

    if request.action == "start":
        return await _start_shift(request, operator, db, redis)
    elif request.action == "end":
        return await _end_shift(request, operator, db, redis)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Action must be 'start' or 'end'"
        )


async def _start_shift(
    request: ShiftRequest, 
    operator: Operator, 
    db: Session,
    redis
) -> ShiftResponse:
    """Start a new shift"""
    # Check if operator already has an active shift
    active_shift = db.query(Shift).filter(
        Shift.operator_id == request.operator_id,
        Shift.status == ShiftStatus.ACTIVE
    ).first()
    
    if active_shift:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Operator {request.operator_id} already has an active shift"
        )
    
    # Create new shift
    shift = Shift(
        operator_id=request.operator_id,
        shift_type=request.shift_type,
        notes=request.notes
    )
    
    db.add(shift)
    db.commit()
    db.refresh(shift)
    
    # Initialize metrics with baseline (current Weight Service state)
    # This allows us to calculate only NEW transactions during this shift
    baseline_metrics = await metrics_service.calculate_shift_metrics(
        shift.start_time, shift.start_time  # Same start/end time = baseline
    )
    
    metrics = ShiftMetrics(
        shift_id=shift.id,
        # Store baseline values to subtract later
        transactions_count=-baseline_metrics.transactions_count,
        total_weight_kg=-baseline_metrics.total_weight_kg,
        trucks_processed=-baseline_metrics.trucks_processed,
        errors_count=-baseline_metrics.errors_count
    )
    db.add(metrics)
    db.commit()
    
    # Cache current shift in Redis
    redis.set(f"current_shift:{request.operator_id}", shift.id, ex=86400)  # 24 hours
    redis.set("active_shift", shift.id, ex=86400)

    # Record metrics
    SHIFTS_STARTED.labels(shift_type=request.shift_type).inc()
    ACTIVE_SHIFT.set(1)

    return ShiftResponse(
        shift_id=shift.id,
        operator_id=shift.operator_id,
        operator_name=operator.name,
        shift_type=shift.shift_type,
        status=shift.status,
        start_time=shift.start_time,
        end_time=shift.end_time,
        duration_hours=None
    )


async def _end_shift(
    request: ShiftRequest, 
    operator: Operator, 
    db: Session,
    redis
) -> ShiftResponse:
    """End an active shift"""
    # Find active shift for operator
    active_shift = db.query(Shift).filter(
        Shift.operator_id == request.operator_id,
        Shift.status == ShiftStatus.ACTIVE
    ).first()
    
    if not active_shift:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No active shift found for operator {request.operator_id}"
        )
    
    # End the shift
    end_time = datetime.now()
    active_shift.end_time = end_time
    active_shift.status = ShiftStatus.COMPLETED
    if request.notes:
        active_shift.notes = request.notes
    
    # Calculate final metrics
    shift_metrics = await metrics_service.calculate_shift_metrics(
        active_shift.start_time, end_time
    )
    
    # Update metrics in database
    db_metrics = db.query(ShiftMetrics).filter(
        ShiftMetrics.shift_id == active_shift.id
    ).first()
    
    if db_metrics:
        db_metrics.transactions_count = shift_metrics.transactions_count
        db_metrics.total_weight_kg = shift_metrics.total_weight_kg
        db_metrics.trucks_processed = shift_metrics.trucks_processed
        db_metrics.errors_count = shift_metrics.errors_count
        db_metrics.avg_processing_time_sec = shift_metrics.avg_processing_time_sec
    
    db.commit()
    db.refresh(active_shift)
    
    # Remove from Redis cache
    redis.delete(f"current_shift:{request.operator_id}")
    redis.delete("active_shift")

    # Record metrics
    SHIFTS_ENDED.labels(shift_type=active_shift.shift_type).inc()
    ACTIVE_SHIFT.set(0)

    duration = (end_time - active_shift.start_time).total_seconds() / 3600
    
    return ShiftResponse(
        shift_id=active_shift.id,
        operator_id=active_shift.operator_id,
        operator_name=operator.name,
        shift_type=active_shift.shift_type,
        status=active_shift.status,
        start_time=active_shift.start_time,
        end_time=active_shift.end_time,
        duration_hours=round(duration, 2)
    )


@router.get("/current", response_model=CurrentShiftResponse)
async def get_current_shift(
    db: Session = Depends(get_db),
    redis = Depends(get_redis)
):
    """Get current active shift and metrics"""
    # Try to get active shift from Redis first
    active_shift_id = redis.get("active_shift")
    
    if not active_shift_id:
        # Fallback to database query
        active_shift = db.query(Shift).filter(
            Shift.status == ShiftStatus.ACTIVE
        ).first()
    else:
        active_shift = db.query(Shift).filter(
            Shift.id == active_shift_id
        ).first()
    
    if not active_shift:
        return CurrentShiftResponse(
            current_shift=None,
            shift_metrics=None,
            last_activity=None
        )
    
    # Get operator info
    operator = db.query(Operator).filter(
        Operator.id == active_shift.operator_id
    ).first()
    
    # Calculate current metrics from shift start time
    current_metrics = await metrics_service.calculate_shift_metrics(
        active_shift.start_time
    )
    
    # Get baseline metrics stored when shift started
    db_metrics = db.query(ShiftMetrics).filter(
        ShiftMetrics.shift_id == active_shift.id
    ).first()
    
    # Calculate delta (current - baseline = shift-only metrics)
    if db_metrics:
        shift_metrics = ShiftMetricsResponse(
            transactions_count=max(0, current_metrics.transactions_count + db_metrics.transactions_count),
            total_weight_kg=max(0, current_metrics.total_weight_kg + float(db_metrics.total_weight_kg)),
            trucks_processed=max(0, current_metrics.trucks_processed + db_metrics.trucks_processed),
            errors_count=max(0, current_metrics.errors_count + db_metrics.errors_count),
            avg_processing_time_sec=current_metrics.avg_processing_time_sec
        )
    else:
        shift_metrics = current_metrics
    
    # Calculate duration
    duration = (datetime.now() - active_shift.start_time).total_seconds() / 3600
    
    shift_response = ShiftResponse(
        shift_id=active_shift.id,
        operator_id=active_shift.operator_id,
        operator_name=operator.name if operator else "Unknown",
        shift_type=active_shift.shift_type,
        status=active_shift.status,
        start_time=active_shift.start_time,
        end_time=active_shift.end_time,
        duration_hours=round(duration, 2)
    )

    # Record current shift metrics
    CURRENT_TRANSACTIONS.set(shift_metrics.transactions_count)
    CURRENT_WEIGHT_KG.set(shift_metrics.total_weight_kg)
    CURRENT_TRUCKS.set(shift_metrics.trucks_processed)

    return CurrentShiftResponse(
        current_shift=shift_response,
        shift_metrics=shift_metrics,
        last_activity=datetime.now()
    )


@router.get("/handoff", response_model=HandoffResponse)
async def get_shift_handoff(
    db: Session = Depends(get_db)
):
    """Get shift handoff information"""
    # Get last completed shift (previous shift)
    previous_shift = db.query(Shift).filter(
        Shift.status == ShiftStatus.COMPLETED
    ).order_by(desc(Shift.end_time)).first()
    
    previous_shift_data = None
    if previous_shift:
        operator = db.query(Operator).filter(
            Operator.id == previous_shift.operator_id
        ).first()
        
        # Get metrics for previous shift
        metrics = db.query(ShiftMetrics).filter(
            ShiftMetrics.shift_id == previous_shift.id
        ).first()
        
        previous_shift_data = {
            "operator_name": operator.name if operator else "Unknown",
            "end_time": previous_shift.end_time.isoformat() if previous_shift.end_time else None,
            "shift_summary": f"Processed {metrics.trucks_processed if metrics else 0} trucks",
            "notes": previous_shift.notes or "No notes",
            "pending_issues": []  # TODO: Implement issue tracking
        }
    
    # Get active sessions from Weight Service
    active_sessions = await metrics_service.get_active_sessions()
    
    # System status
    current_status = {
        "timestamp": datetime.now().isoformat(),
        "system_status": "operational"
    }
    
    return HandoffResponse(
        previous_shift=previous_shift_data,
        current_status=current_status,
        active_sessions=[
            ActiveSession(**session) for session in active_sessions
        ],
        system_alerts=[],
        pending_issues=[]
    )