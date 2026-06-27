"""Financial management service."""
from datetime import datetime
from typing import Optional

from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from src.models.database import FinancialMovement
from src.models.enums import MovementType, Responsible
from src.models.schemas import FinancialMovementCreateSchema, FinancialSummarySchema


class FinancialService:
    """Service for financial operations."""

    @staticmethod
    def create_movement(db: Session, movement: FinancialMovementCreateSchema) -> FinancialMovement:
        """Create a new financial movement."""
        last_movement = db.query(FinancialMovement).order_by(desc(FinancialMovement.date)).first()
        last_balance = last_movement.balance if last_movement else 0.0

        if movement.movement_type == MovementType.APORTE:
            new_balance = last_balance + movement.value
        elif movement.movement_type == MovementType.PAGAMENTO_LEVAN:
            new_balance = last_balance - movement.value
        else:  # PAGAMENTO_CLIENTE
            new_balance = last_balance  # Doesn't affect balance directly

        db_movement = FinancialMovement(
            date=movement.date,
            asset=movement.asset,
            movement_type=movement.movement_type,
            description=movement.description,
            responsible=movement.responsible,
            value=movement.value,
            balance=new_balance,
            notes=movement.notes,
            extra_data=movement.extra_data,
        )
        db.add(db_movement)
        db.commit()
        db.refresh(db_movement)
        return db_movement

    @staticmethod
    def get_movements(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        asset: Optional[str] = None,
        responsible: Optional[Responsible] = None,
        movement_type: Optional[MovementType] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> tuple[list[FinancialMovement], int]:
        """Get movements with filters."""
        query = db.query(FinancialMovement)

        if asset:
            query = query.filter(FinancialMovement.asset.ilike(f"%{asset}%"))
        if responsible:
            query = query.filter(FinancialMovement.responsible == responsible)
        if movement_type:
            query = query.filter(FinancialMovement.movement_type == movement_type)
        if start_date:
            query = query.filter(FinancialMovement.date >= start_date)
        if end_date:
            query = query.filter(FinancialMovement.date <= end_date)

        total = query.count()
        movements = query.order_by(desc(FinancialMovement.date)).offset(skip).limit(limit).all()
        return movements, total

    @staticmethod
    def get_summary(db: Session) -> FinancialSummarySchema:
        """Get financial summary."""
        total_aporte = db.query(func.sum(FinancialMovement.value)).filter(
            FinancialMovement.movement_type == MovementType.APORTE
        ).scalar() or 0.0

        total_pagamento_cliente = db.query(func.sum(FinancialMovement.value)).filter(
            FinancialMovement.movement_type == MovementType.PAGAMENTO_CLIENTE
        ).scalar() or 0.0

        total_pagamento_levan = db.query(func.sum(FinancialMovement.value)).filter(
            FinancialMovement.movement_type == MovementType.PAGAMENTO_LEVAN
        ).scalar() or 0.0

        last_movement = db.query(FinancialMovement).order_by(desc(FinancialMovement.date)).first()
        current_balance = last_movement.balance if last_movement else 0.0

        movements_count = db.query(func.count(FinancialMovement.id)).scalar() or 0

        return FinancialSummarySchema(
            total_aporte=total_aporte,
            total_pagamento_cliente=total_pagamento_cliente,
            total_pagamento_levan=total_pagamento_levan,
            current_balance=current_balance,
            movements_count=movements_count,
        )

    @staticmethod
    def update_movement(
        db: Session, movement_id: str, updates: dict
    ) -> Optional[FinancialMovement]:
        """Update a financial movement."""
        movement = db.query(FinancialMovement).filter(FinancialMovement.id == movement_id).first()
        if not movement:
            return None

        for key, value in updates.items():
            if value is not None:
                setattr(movement, key, value)

        db.commit()
        db.refresh(movement)
        return movement

    @staticmethod
    def delete_movement(db: Session, movement_id: str) -> bool:
        """Delete a financial movement."""
        movement = db.query(FinancialMovement).filter(FinancialMovement.id == movement_id).first()
        if not movement:
            return False

        db.delete(movement)
        db.commit()
        return True

    @staticmethod
    def get_balance_by_asset(db: Session) -> dict[str, float]:
        """Get balance grouped by asset."""
        movements = db.query(FinancialMovement).order_by(FinancialMovement.date).all()
        balances = {}

        for movement in movements:
            if movement.asset not in balances:
                balances[movement.asset] = 0.0

            if movement.movement_type == MovementType.APORTE:
                balances[movement.asset] += movement.value
            elif movement.movement_type == MovementType.PAGAMENTO_LEVAN:
                balances[movement.asset] -= movement.value

        return balances
