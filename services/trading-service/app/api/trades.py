"""Trade plans API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from pydantic import BaseModel
from typing import Optional

from app.core.database import get_db
from app.models.trading import TradePlan, OrderSide

router = APIRouter()


class TradePlanCreate(BaseModel):
    symbol: str
    side: str
    entry_price: Optional[float] = None
    target_price: Optional[float] = None
    stop_loss_price: Optional[float] = None
    quantity: Optional[float] = None
    thesis: Optional[str] = None


@router.post("/plans")
async def create_trade_plan(
    data: TradePlanCreate,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Create a new trade plan."""
    user_id = UUID(x_user_id)
    
    # Calculate risk/reward ratio
    risk_reward = None
    if data.entry_price and data.target_price and data.stop_loss_price:
        potential_profit = abs(data.target_price - data.entry_price)
        potential_loss = abs(data.entry_price - data.stop_loss_price)
        if potential_loss > 0:
            risk_reward = round(potential_profit / potential_loss, 2)
    
    plan = TradePlan(
        user_id=user_id,
        symbol=data.symbol.upper(),
        side=OrderSide(data.side),
        entry_price=data.entry_price,
        target_price=data.target_price,
        stop_loss_price=data.stop_loss_price,
        quantity=data.quantity,
        thesis=data.thesis,
        risk_reward_ratio=risk_reward,
        status="draft",
    )
    db.add(plan)
    await db.commit()
    await db.refresh(plan)
    
    return {
        "id": str(plan.id),
        "symbol": plan.symbol,
        "side": plan.side.value,
        "entry_price": plan.entry_price,
        "target_price": plan.target_price,
        "stop_loss_price": plan.stop_loss_price,
        "quantity": plan.quantity,
        "thesis": plan.thesis,
        "risk_reward_ratio": plan.risk_reward_ratio,
        "status": plan.status,
    }


@router.get("/plans")
async def list_trade_plans(
    status: Optional[str] = None,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """List all trade plans."""
    user_id = UUID(x_user_id)
    
    query = select(TradePlan).where(TradePlan.user_id == user_id).order_by(TradePlan.created_at.desc())
    
    if status:
        query = query.where(TradePlan.status == status)
    
    result = await db.execute(query)
    plans = result.scalars().all()
    
    return {
        "count": len(plans),
        "plans": [
            {
                "id": str(p.id),
                "symbol": p.symbol,
                "side": p.side.value,
                "entry_price": p.entry_price,
                "target_price": p.target_price,
                "stop_loss_price": p.stop_loss_price,
                "quantity": p.quantity,
                "risk_reward_ratio": p.risk_reward_ratio,
                "status": p.status,
                "created_at": p.created_at.isoformat(),
            }
            for p in plans
        ],
    }


@router.get("/plans/{plan_id}")
async def get_trade_plan(
    plan_id: UUID,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific trade plan."""
    user_id = UUID(x_user_id)
    
    query = select(TradePlan).where(TradePlan.id == plan_id, TradePlan.user_id == user_id)
    result = await db.execute(query)
    plan = result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Trade plan not found")
    
    return {
        "id": str(plan.id),
        "symbol": plan.symbol,
        "side": plan.side.value,
        "entry_price": plan.entry_price,
        "target_price": plan.target_price,
        "stop_loss_price": plan.stop_loss_price,
        "quantity": plan.quantity,
        "thesis": plan.thesis,
        "risk_reward_ratio": plan.risk_reward_ratio,
        "status": plan.status,
        "created_at": plan.created_at.isoformat(),
    }
