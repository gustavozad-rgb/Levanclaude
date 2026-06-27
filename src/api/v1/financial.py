"""Financial management API endpoints."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.app.dependencies import get_db
from src.models.enums import MovementType, Responsible
from src.models.schemas import (
    FinancialMovementCreateSchema,
    FinancialMovementListSchema,
    FinancialMovementSchema,
    FinancialMovementUpdateSchema,
    FinancialSummarySchema,
)
from src.services.financial import FinancialService

router = APIRouter(prefix="/api/v1/financial", tags=["financial"])


@router.post("/movements", response_model=FinancialMovementSchema)
def create_movement(
    movement: FinancialMovementCreateSchema, db: Session = Depends(get_db)
):
    """Create a new financial movement."""
    db_movement = FinancialService.create_movement(db, movement)
    return db_movement


@router.get("/movements", response_model=FinancialMovementListSchema)
def list_movements(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    asset: Optional[str] = None,
    responsible: Optional[Responsible] = None,
    movement_type: Optional[MovementType] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
):
    """List financial movements with filters."""
    movements, total = FinancialService.get_movements(
        db,
        skip=skip,
        limit=limit,
        asset=asset,
        responsible=responsible,
        movement_type=movement_type,
        start_date=start_date,
        end_date=end_date,
    )
    return FinancialMovementListSchema(
        data=movements,
        total=total,
        page=skip // limit + 1,
        per_page=limit,
    )


@router.get("/movements/{movement_id}", response_model=FinancialMovementSchema)
def get_movement(movement_id: UUID, db: Session = Depends(get_db)):
    """Get a specific financial movement."""
    from src.models.database import FinancialMovement
    movement = db.query(FinancialMovement).filter(FinancialMovement.id == movement_id).first()
    if not movement:
        raise HTTPException(status_code=404, detail="Movement not found")
    return movement


@router.put("/movements/{movement_id}", response_model=FinancialMovementSchema)
def update_movement(
    movement_id: UUID,
    updates: FinancialMovementUpdateSchema,
    db: Session = Depends(get_db),
):
    """Update a financial movement."""
    movement = FinancialService.update_movement(
        db, str(movement_id), updates.dict(exclude_unset=True)
    )
    if not movement:
        raise HTTPException(status_code=404, detail="Movement not found")
    return movement


@router.delete("/movements/{movement_id}")
def delete_movement(movement_id: UUID, db: Session = Depends(get_db)):
    """Delete a financial movement."""
    if not FinancialService.delete_movement(db, str(movement_id)):
        raise HTTPException(status_code=404, detail="Movement not found")
    return {"message": "Movement deleted successfully"}


@router.get("/summary", response_model=FinancialSummarySchema)
def get_summary(db: Session = Depends(get_db)):
    """Get financial summary."""
    return FinancialService.get_summary(db)


@router.get("/balance-by-asset")
def get_balance_by_asset(db: Session = Depends(get_db)):
    """Get balance grouped by asset."""
    balances = FinancialService.get_balance_by_asset(db)
    return balances
