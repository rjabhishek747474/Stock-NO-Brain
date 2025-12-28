"""
Risk Management API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user_id
from app.services.risk_engine import risk_engine, RiskLimits

router = APIRouter(prefix="/risk", tags=["risk"])


class ValidateOrderRequest(BaseModel):
    symbol: str
    side: str  # buy or sell
    quantity: float
    price: float


class PositionSizeRequest(BaseModel):
    portfolio_value: float
    entry_price: float
    stop_loss_price: float
    risk_percent: Optional[float] = 2.0


class RiskRewardRequest(BaseModel):
    entry_price: float
    target_price: float
    stop_loss_price: float


@router.post("/validate")
async def validate_order(
    data: ValidateOrderRequest,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Validate an order against risk management rules before placement.
    
    Returns whether the order is allowed and any warnings/suggestions.
    """
    result = await risk_engine.validate_order(
        db=db,
        user_id=UUID(user_id),
        symbol=data.symbol.upper(),
        side=data.side.lower(),
        quantity=data.quantity,
        price=data.price,
    )
    
    return {
        "allowed": result.allowed,
        "reason": result.reason,
        "warnings": result.warnings,
        "suggested_quantity": result.suggested_quantity,
    }


@router.post("/position-size")
async def calculate_position_size(
    data: PositionSizeRequest,
    user_id: str = Depends(get_current_user_id),
):
    """
    Calculate optimal position size based on risk parameters.
    
    Uses the 2% rule by default: risk 2% of portfolio per trade.
    """
    result = risk_engine.calculate_position_size(
        portfolio_value=data.portfolio_value,
        entry_price=data.entry_price,
        stop_loss_price=data.stop_loss_price,
        risk_percent=data.risk_percent,
    )
    
    return result


@router.post("/risk-reward")
async def calculate_risk_reward(
    data: RiskRewardRequest,
    user_id: str = Depends(get_current_user_id),
):
    """
    Calculate risk/reward ratio for a trade setup.
    
    Returns the ratio and whether it's considered favorable (>= 2:1).
    """
    result = risk_engine.calculate_risk_reward(
        entry_price=data.entry_price,
        target_price=data.target_price,
        stop_loss_price=data.stop_loss_price,
    )
    
    return result


@router.get("/limits")
async def get_risk_limits(
    user_id: str = Depends(get_current_user_id),
):
    """Get current risk limit configuration."""
    limits = risk_engine.limits
    
    return {
        "max_position_percent": limits.max_position_percent,
        "max_order_percent": limits.max_order_percent,
        "max_daily_loss_percent": limits.max_daily_loss_percent,
        "max_total_positions": limits.max_total_positions,
        "min_cash_reserve_percent": limits.min_cash_reserve_percent,
    }
