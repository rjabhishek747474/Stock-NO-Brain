"""Orders API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel
from typing import Optional
import httpx

from app.core.database import get_db
from app.core.config import settings
from app.models.trading import PaperAccount, PaperOrder, PaperPosition, PaperTrade, OrderType, OrderSide, OrderStatus

router = APIRouter()


class PlaceOrderRequest(BaseModel):
    symbol: str
    side: str  # buy or sell
    order_type: str = "market"  # market, limit
    quantity: float
    price: Optional[float] = None  # For limit orders
    notes: Optional[str] = None


@router.post("/orders")
async def place_order(
    data: PlaceOrderRequest,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Place a new order."""
    user_id = UUID(x_user_id)
    
    # Get account
    query = select(PaperAccount).where(PaperAccount.user_id == user_id)
    result = await db.execute(query)
    account = result.scalar_one_or_none()
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found. Create one first.")
    
    # Get current price from market service
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{data.symbol}/quote",
                timeout=30.0,
            )
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail=f"Stock {data.symbol} not found")
            quote = response.json()
            current_price = quote.get("price")
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Market data service unavailable")
    
    if not current_price:
        raise HTTPException(status_code=400, detail="Could not get current price")
    
    # Determine execution price
    if data.order_type == "market":
        exec_price = current_price
    elif data.order_type == "limit":
        if not data.price:
            raise HTTPException(status_code=400, detail="Limit orders require a price")
        exec_price = data.price
        # For simplicity, execute immediately if price is favorable
        if data.side == "buy" and data.price < current_price:
            # Limit buy below market - would normally wait
            pass
        elif data.side == "sell" and data.price > current_price:
            # Limit sell above market - would normally wait
            pass
    else:
        exec_price = current_price
    
    total_cost = data.quantity * exec_price
    
    # Validate order
    if data.side == "buy":
        if total_cost > account.cash_balance:
            raise HTTPException(status_code=400, detail="Insufficient funds")
    elif data.side == "sell":
        # Check if we have the position
        pos_query = select(PaperPosition).where(
            PaperPosition.user_id == user_id,
            PaperPosition.symbol == data.symbol.upper(),
        )
        pos_result = await db.execute(pos_query)
        position = pos_result.scalar_one_or_none()
        if not position or position.quantity < data.quantity:
            raise HTTPException(status_code=400, detail="Insufficient shares")
    
    # Create order
    order = PaperOrder(
        account_id=account.id,
        user_id=user_id,
        symbol=data.symbol.upper(),
        side=OrderSide(data.side),
        order_type=OrderType(data.order_type),
        quantity=data.quantity,
        price=data.price,
        filled_quantity=data.quantity,  # Immediate fill for market orders
        filled_price=exec_price,
        status=OrderStatus.FILLED,
        notes=data.notes,
        filled_at=datetime.utcnow(),
    )
    db.add(order)
    await db.flush()  # Flush to get order.id for trade record
    
    # Create trade record
    trade = PaperTrade(
        account_id=account.id,
        order_id=order.id,
        user_id=user_id,
        symbol=data.symbol.upper(),
        side=OrderSide(data.side),
        quantity=data.quantity,
        price=exec_price,
        total_value=total_cost,
    )
    db.add(trade)
    
    # Update account and positions
    if data.side == "buy":
        account.cash_balance -= total_cost
        
        # Update or create position
        pos_query = select(PaperPosition).where(
            PaperPosition.user_id == user_id,
            PaperPosition.symbol == data.symbol.upper(),
        )
        pos_result = await db.execute(pos_query)
        position = pos_result.scalar_one_or_none()
        
        if position:
            # Average cost calculation
            total_qty = position.quantity + data.quantity
            total_cost_basis = (position.quantity * position.average_cost) + (data.quantity * exec_price)
            position.average_cost = total_cost_basis / total_qty
            position.quantity = total_qty
        else:
            position = PaperPosition(
                account_id=account.id,
                user_id=user_id,
                symbol=data.symbol.upper(),
                quantity=data.quantity,
                average_cost=exec_price,
                current_price=exec_price,
                market_value=data.quantity * exec_price,
                unrealized_pnl=0,
                unrealized_pnl_percent=0,
            )
            db.add(position)
    
    elif data.side == "sell":
        account.cash_balance += total_cost
        
        # Update position
        pos_query = select(PaperPosition).where(
            PaperPosition.user_id == user_id,
            PaperPosition.symbol == data.symbol.upper(),
        )
        pos_result = await db.execute(pos_query)
        position = pos_result.scalar_one_or_none()
        
        if position:
            # Calculate realized P&L
            realized_pnl = (exec_price - position.average_cost) * data.quantity
            trade.realized_pnl = realized_pnl
            
            position.quantity -= data.quantity
            if position.quantity <= 0:
                await db.delete(position)
    
    await db.commit()
    await db.refresh(order)
    
    return {
        "order_id": str(order.id),
        "symbol": order.symbol,
        "side": order.side.value,
        "quantity": order.quantity,
        "price": exec_price,
        "total_value": total_cost,
        "status": order.status.value,
        "filled_at": order.filled_at.isoformat() if order.filled_at else None,
    }


@router.get("/orders")
async def list_orders(
    status: Optional[str] = None,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """List all orders."""
    user_id = UUID(x_user_id)
    
    query = select(PaperOrder).where(PaperOrder.user_id == user_id).order_by(PaperOrder.created_at.desc())
    
    if status:
        query = query.where(PaperOrder.status == OrderStatus(status))
    
    result = await db.execute(query)
    orders = result.scalars().all()
    
    return {
        "count": len(orders),
        "orders": [
            {
                "id": str(o.id),
                "symbol": o.symbol,
                "side": o.side.value,
                "order_type": o.order_type.value,
                "quantity": o.quantity,
                "price": o.price,
                "filled_quantity": o.filled_quantity,
                "filled_price": o.filled_price,
                "status": o.status.value,
                "created_at": o.created_at.isoformat(),
                "filled_at": o.filled_at.isoformat() if o.filled_at else None,
            }
            for o in orders
        ],
    }


@router.delete("/orders/{order_id}")
async def cancel_order(
    order_id: UUID,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Cancel an open order."""
    user_id = UUID(x_user_id)
    
    query = select(PaperOrder).where(
        PaperOrder.id == order_id,
        PaperOrder.user_id == user_id,
    )
    result = await db.execute(query)
    order = result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.status not in [OrderStatus.PENDING, OrderStatus.OPEN]:
        raise HTTPException(status_code=400, detail="Order cannot be cancelled")
    
    order.status = OrderStatus.CANCELLED
    await db.commit()
    
    return {"success": True, "message": "Order cancelled"}
