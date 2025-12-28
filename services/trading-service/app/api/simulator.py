"""Simulator account API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from pydantic import BaseModel
from typing import Optional

from app.core.database import get_db
from app.core.config import settings
from app.models.trading import PaperAccount

router = APIRouter()


class CreateAccountRequest(BaseModel):
    name: Optional[str] = "Paper Account"
    initial_balance: Optional[float] = None


@router.post("/account")
async def create_account(
    data: CreateAccountRequest,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Create a new paper trading account."""
    user_id = UUID(x_user_id)
    
    # Check if account exists
    query = select(PaperAccount).where(PaperAccount.user_id == user_id)
    result = await db.execute(query)
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(status_code=400, detail="Account already exists")
    
    initial_balance = data.initial_balance or settings.INITIAL_BALANCE
    
    account = PaperAccount(
        user_id=user_id,
        name=data.name,
        initial_balance=initial_balance,
        cash_balance=initial_balance,
        total_value=initial_balance,
    )
    db.add(account)
    await db.commit()
    await db.refresh(account)
    
    return {
        "id": str(account.id),
        "name": account.name,
        "initial_balance": account.initial_balance,
        "cash_balance": account.cash_balance,
        "total_value": account.total_value,
        "created_at": account.created_at.isoformat(),
    }


@router.get("/account")
async def get_account(
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Get paper trading account."""
    user_id = UUID(x_user_id)
    
    query = select(PaperAccount).where(PaperAccount.user_id == user_id)
    result = await db.execute(query)
    account = result.scalar_one_or_none()
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found. Create one first.")
    
    # Calculate P&L
    pnl = account.total_value - account.initial_balance
    pnl_percent = (pnl / account.initial_balance) * 100 if account.initial_balance > 0 else 0
    
    return {
        "id": str(account.id),
        "name": account.name,
        "initial_balance": account.initial_balance,
        "cash_balance": account.cash_balance,
        "total_value": account.total_value,
        "pnl": round(pnl, 2),
        "pnl_percent": round(pnl_percent, 2),
        "created_at": account.created_at.isoformat(),
    }


@router.post("/account/reset")
async def reset_account(
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Reset paper trading account to initial balance."""
    user_id = UUID(x_user_id)
    
    query = select(PaperAccount).where(PaperAccount.user_id == user_id)
    result = await db.execute(query)
    account = result.scalar_one_or_none()
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    account.cash_balance = account.initial_balance
    account.total_value = account.initial_balance
    
    # TODO: Also clear positions and orders
    
    await db.commit()
    
    return {"success": True, "message": "Account reset to initial balance"}
