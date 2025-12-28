"""Positions API endpoints."""

from fastapi import APIRouter, Depends, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
import httpx

from app.core.database import get_db
from app.core.config import settings
from app.models.trading import PaperPosition, PaperAccount

router = APIRouter()


@router.get("/positions")
async def list_positions(
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """List all positions with current values."""
    user_id = UUID(x_user_id)
    
    query = select(PaperPosition).where(PaperPosition.user_id == user_id)
    result = await db.execute(query)
    positions = result.scalars().all()
    
    # Update with current prices
    updated_positions = []
    total_market_value = 0
    total_unrealized_pnl = 0
    
    for pos in positions:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{pos.symbol}/quote",
                    timeout=10.0,
                )
                if response.status_code == 200:
                    quote = response.json()
                    current_price = quote.get("price", pos.current_price)
                else:
                    current_price = pos.current_price or pos.average_cost
        except:
            current_price = pos.current_price or pos.average_cost
        
        market_value = pos.quantity * current_price
        cost_basis = pos.quantity * pos.average_cost
        unrealized_pnl = market_value - cost_basis
        unrealized_pnl_percent = (unrealized_pnl / cost_basis * 100) if cost_basis > 0 else 0
        
        total_market_value += market_value
        total_unrealized_pnl += unrealized_pnl
        
        updated_positions.append({
            "id": str(pos.id),
            "symbol": pos.symbol,
            "quantity": pos.quantity,
            "average_cost": round(pos.average_cost, 2),
            "current_price": round(current_price, 2),
            "market_value": round(market_value, 2),
            "cost_basis": round(cost_basis, 2),
            "unrealized_pnl": round(unrealized_pnl, 2),
            "unrealized_pnl_percent": round(unrealized_pnl_percent, 2),
        })
    
    return {
        "count": len(updated_positions),
        "total_market_value": round(total_market_value, 2),
        "total_unrealized_pnl": round(total_unrealized_pnl, 2),
        "positions": updated_positions,
    }


@router.get("/pnl")
async def get_pnl(
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Get P&L summary."""
    user_id = UUID(x_user_id)
    
    # Get account
    acc_query = select(PaperAccount).where(PaperAccount.user_id == user_id)
    acc_result = await db.execute(acc_query)
    account = acc_result.scalar_one_or_none()
    
    if not account:
        return {"error": "Account not found"}
    
    # Get positions value
    pos_query = select(PaperPosition).where(PaperPosition.user_id == user_id)
    pos_result = await db.execute(pos_query)
    positions = pos_result.scalars().all()
    
    positions_value = 0
    unrealized_pnl = 0
    
    for pos in positions:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{pos.symbol}/quote",
                    timeout=10.0,
                )
                if response.status_code == 200:
                    quote = response.json()
                    current_price = quote.get("price", pos.average_cost)
                else:
                    current_price = pos.average_cost
        except:
            current_price = pos.average_cost
        
        market_value = pos.quantity * current_price
        cost_basis = pos.quantity * pos.average_cost
        positions_value += market_value
        unrealized_pnl += (market_value - cost_basis)
    
    total_value = account.cash_balance + positions_value
    total_pnl = total_value - account.initial_balance
    total_pnl_percent = (total_pnl / account.initial_balance * 100) if account.initial_balance > 0 else 0
    
    return {
        "initial_balance": account.initial_balance,
        "cash_balance": round(account.cash_balance, 2),
        "positions_value": round(positions_value, 2),
        "total_value": round(total_value, 2),
        "total_pnl": round(total_pnl, 2),
        "total_pnl_percent": round(total_pnl_percent, 2),
        "unrealized_pnl": round(unrealized_pnl, 2),
    }
