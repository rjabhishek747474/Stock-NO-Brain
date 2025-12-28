"""
Watchlist API - New Feature
Allows users to create and manage stock watchlists
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from uuid import uuid4

from app.core.database import get_db
from app.api.deps import get_current_user_id

router = APIRouter(prefix="/watchlists", tags=["watchlists"])


# Pydantic models
class WatchlistCreate(BaseModel):
    name: str
    description: Optional[str] = None


class WatchlistStockAdd(BaseModel):
    symbol: str
    notes: Optional[str] = None


class WatchlistResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    stocks: List[dict]
    created_at: datetime
    updated_at: datetime


# In-memory storage (replace with DB in production)
watchlists_db: dict = {}


@router.get("")
async def list_watchlists(
    user_id: str = Depends(get_current_user_id)
):
    """List all user watchlists."""
    user_watchlists = [
        w for w in watchlists_db.values() 
        if w["user_id"] == user_id
    ]
    return {"watchlists": user_watchlists}


@router.post("")
async def create_watchlist(
    data: WatchlistCreate,
    user_id: str = Depends(get_current_user_id)
):
    """Create a new watchlist."""
    watchlist_id = str(uuid4())
    now = datetime.utcnow()
    
    watchlist = {
        "id": watchlist_id,
        "user_id": user_id,
        "name": data.name,
        "description": data.description,
        "stocks": [],
        "created_at": now,
        "updated_at": now,
    }
    
    watchlists_db[watchlist_id] = watchlist
    return watchlist


@router.get("/{watchlist_id}")
async def get_watchlist(
    watchlist_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Get a specific watchlist."""
    watchlist = watchlists_db.get(watchlist_id)
    if not watchlist or watchlist["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    return watchlist


@router.post("/{watchlist_id}/stocks")
async def add_stock_to_watchlist(
    watchlist_id: str,
    data: WatchlistStockAdd,
    user_id: str = Depends(get_current_user_id)
):
    """Add a stock to watchlist."""
    watchlist = watchlists_db.get(watchlist_id)
    if not watchlist or watchlist["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    
    # Check if stock already in watchlist
    if any(s["symbol"] == data.symbol.upper() for s in watchlist["stocks"]):
        raise HTTPException(status_code=400, detail="Stock already in watchlist")
    
    stock_entry = {
        "symbol": data.symbol.upper(),
        "notes": data.notes,
        "added_at": datetime.utcnow(),
    }
    
    watchlist["stocks"].append(stock_entry)
    watchlist["updated_at"] = datetime.utcnow()
    
    return watchlist


@router.delete("/{watchlist_id}/stocks/{symbol}")
async def remove_stock_from_watchlist(
    watchlist_id: str,
    symbol: str,
    user_id: str = Depends(get_current_user_id)
):
    """Remove a stock from watchlist."""
    watchlist = watchlists_db.get(watchlist_id)
    if not watchlist or watchlist["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    
    watchlist["stocks"] = [
        s for s in watchlist["stocks"] 
        if s["symbol"] != symbol.upper()
    ]
    watchlist["updated_at"] = datetime.utcnow()
    
    return watchlist


@router.delete("/{watchlist_id}")
async def delete_watchlist(
    watchlist_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Delete a watchlist."""
    watchlist = watchlists_db.get(watchlist_id)
    if not watchlist or watchlist["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    
    del watchlists_db[watchlist_id]
    return {"message": "Watchlist deleted"}
