from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Operator
from ..schemas import OperatorCreate, OperatorResponse

router = APIRouter()


@router.get("/", response_model=List[OperatorResponse])
async def get_operators(
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """Get all operators, optionally filtered by active status"""
    query = db.query(Operator)
    if active_only:
        query = query.filter(Operator.active == True)
    
    operators = query.order_by(Operator.id).all()
    return operators


@router.post("/", response_model=OperatorResponse, status_code=status.HTTP_201_CREATED)
async def create_operator(
    operator: OperatorCreate,
    db: Session = Depends(get_db)
):
    """Create a new operator"""
    # Check if operator ID already exists
    existing = db.query(Operator).filter(Operator.id == operator.id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Operator with ID {operator.id} already exists"
        )
    
    db_operator = Operator(**operator.dict())
    db.add(db_operator)
    db.commit()
    db.refresh(db_operator)
    
    return db_operator


@router.get("/{operator_id}", response_model=OperatorResponse)
async def get_operator(
    operator_id: str,
    db: Session = Depends(get_db)
):
    """Get operator by ID"""
    operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if not operator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Operator {operator_id} not found"
        )
    
    return operator


@router.patch("/{operator_id}", response_model=OperatorResponse)
async def update_operator(
    operator_id: str,
    updates: dict,
    db: Session = Depends(get_db)
):
    """Update operator (e.g., deactivate)"""
    operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if not operator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Operator {operator_id} not found"
        )
    
    # Update allowed fields
    allowed_fields = {"name", "role", "active"}
    for field, value in updates.items():
        if field in allowed_fields and hasattr(operator, field):
            setattr(operator, field, value)
    
    db.commit()
    db.refresh(operator)
    
    return operator