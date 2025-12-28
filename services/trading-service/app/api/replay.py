"""
Historical Replay API
Trade on any past date as if it's live.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
import httpx

from app.core.config import settings
from app.api.deps import get_current_user_id

router = APIRouter(prefix="/replay", tags=["replay"])


class ReplaySession(BaseModel):
    """Active replay session state."""
    session_id: str
    start_date: str
    current_date: str
    end_date: str
    speed: float  # 1.0 = real-time, 2.0 = 2x speed
    is_paused: bool = False


class StartReplayRequest(BaseModel):
    symbol: str
    start_date: str  # YYYY-MM-DD
    end_date: Optional[str] = None  # Defaults to today
    speed: float = 1.0


# In-memory replay sessions (in production, use Redis)
active_sessions = {}


@router.post("/start")
async def start_replay(
    data: StartReplayRequest,
    user_id: str = Depends(get_current_user_id),
):
    """
    Start a historical replay session.
    
    This creates a session where you can trade using historical prices
    as if you were trading on that date.
    """
    import uuid
    
    session_id = str(uuid.uuid4())
    
    # Validate dates
    try:
        start = datetime.strptime(data.start_date, "%Y-%m-%d")
        end = datetime.strptime(data.end_date, "%Y-%m-%d") if data.end_date else datetime.now()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    if start >= end:
        raise HTTPException(status_code=400, detail="End date must be after start date")
    
    if start > datetime.now():
        raise HTTPException(status_code=400, detail="Start date cannot be in the future")
    
    # Fetch historical data to validate symbol
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{data.symbol.upper()}/prices",
                params={"period": "5y", "interval": "1d"},
                timeout=30.0,
            )
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail=f"No data found for {data.symbol}")
            
            price_data = response.json()
            prices = price_data.get("prices", [])
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Market data service unavailable")
    
    if not prices:
        raise HTTPException(status_code=404, detail="No historical data available")
    
    # Store session
    session = {
        "session_id": session_id,
        "user_id": user_id,
        "symbol": data.symbol.upper(),
        "start_date": data.start_date,
        "current_date": data.start_date,
        "end_date": data.end_date or datetime.now().strftime("%Y-%m-%d"),
        "speed": data.speed,
        "is_paused": False,
        "prices": prices,  # Cache for playback
        "current_index": 0,
    }
    
    active_sessions[session_id] = session
    
    return {
        "session_id": session_id,
        "symbol": data.symbol.upper(),
        "start_date": data.start_date,
        "current_date": data.start_date,
        "end_date": session["end_date"],
        "speed": data.speed,
        "total_days": (end - start).days,
        "message": "Replay session started. Use /replay/{session_id}/tick to advance.",
    }


@router.get("/{session_id}")
async def get_replay_session(
    session_id: str,
    user_id: str = Depends(get_current_user_id),
):
    """Get current state of a replay session."""
    session = active_sessions.get(session_id)
    
    if not session or session["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get current price from cached data
    current_price = None
    if session["current_index"] < len(session["prices"]):
        current_price = session["prices"][session["current_index"]]
    
    return {
        "session_id": session_id,
        "symbol": session["symbol"],
        "start_date": session["start_date"],
        "current_date": session["current_date"],
        "end_date": session["end_date"],
        "speed": session["speed"],
        "is_paused": session["is_paused"],
        "current_price": current_price,
        "progress_percent": round((session["current_index"] / max(len(session["prices"]), 1)) * 100, 2),
    }


@router.post("/{session_id}/tick")
async def advance_replay(
    session_id: str,
    days: int = Query(default=1, ge=1, le=30),
    user_id: str = Depends(get_current_user_id),
):
    """
    Advance the replay by N days.
    
    Returns the prices for each day advanced.
    """
    session = active_sessions.get(session_id)
    
    if not session or session["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session["is_paused"]:
        raise HTTPException(status_code=400, detail="Session is paused")
    
    prices = session["prices"]
    current_idx = session["current_index"]
    
    # Get prices for the requested days
    day_prices = []
    for i in range(days):
        if current_idx + i >= len(prices):
            break
        day_prices.append(prices[current_idx + i])
    
    # Update session state
    new_idx = min(current_idx + days, len(prices) - 1)
    session["current_index"] = new_idx
    
    if new_idx < len(prices):
        session["current_date"] = prices[new_idx].get("date", session["current_date"])
    
    is_ended = new_idx >= len(prices) - 1
    
    return {
        "session_id": session_id,
        "days_advanced": len(day_prices),
        "current_date": session["current_date"],
        "prices": day_prices,
        "is_ended": is_ended,
        "progress_percent": round((new_idx / max(len(prices), 1)) * 100, 2),
    }


@router.post("/{session_id}/pause")
async def pause_replay(
    session_id: str,
    user_id: str = Depends(get_current_user_id),
):
    """Pause the replay session."""
    session = active_sessions.get(session_id)
    
    if not session or session["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session["is_paused"] = True
    
    return {"success": True, "message": "Session paused"}


@router.post("/{session_id}/resume")
async def resume_replay(
    session_id: str,
    user_id: str = Depends(get_current_user_id),
):
    """Resume a paused replay session."""
    session = active_sessions.get(session_id)
    
    if not session or session["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session["is_paused"] = False
    
    return {"success": True, "message": "Session resumed"}


@router.post("/{session_id}/jump")
async def jump_to_date(
    session_id: str,
    target_date: str = Query(..., description="Target date (YYYY-MM-DD)"),
    user_id: str = Depends(get_current_user_id),
):
    """Jump to a specific date in the replay."""
    session = active_sessions.get(session_id)
    
    if not session or session["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Find the index for the target date
    prices = session["prices"]
    target_idx = None
    
    for i, p in enumerate(prices):
        if p.get("date", "").startswith(target_date):
            target_idx = i
            break
    
    if target_idx is None:
        raise HTTPException(status_code=404, detail=f"No data for date {target_date}")
    
    session["current_index"] = target_idx
    session["current_date"] = target_date
    
    return {
        "success": True,
        "current_date": target_date,
        "current_price": prices[target_idx],
    }


@router.delete("/{session_id}")
async def end_replay(
    session_id: str,
    user_id: str = Depends(get_current_user_id),
):
    """End and delete a replay session."""
    session = active_sessions.get(session_id)
    
    if not session or session["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del active_sessions[session_id]
    
    return {"success": True, "message": "Session ended"}


@router.get("/{session_id}/price")
async def get_replay_price(
    session_id: str,
    symbol: Optional[str] = None,
    user_id: str = Depends(get_current_user_id),
):
    """
    Get the price at the current replay date.
    
    Use this when placing orders in replay mode.
    """
    session = active_sessions.get(session_id)
    
    if not session or session["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # If symbol matches session, return cached price
    if not symbol or symbol.upper() == session["symbol"]:
        if session["current_index"] < len(session["prices"]):
            price_data = session["prices"][session["current_index"]]
            return {
                "symbol": session["symbol"],
                "date": session["current_date"],
                "price": price_data.get("close"),
                "open": price_data.get("open"),
                "high": price_data.get("high"),
                "low": price_data.get("low"),
                "volume": price_data.get("volume"),
            }
    
    raise HTTPException(status_code=404, detail="Price not available")
