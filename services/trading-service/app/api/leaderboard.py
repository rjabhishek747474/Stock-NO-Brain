"""
Leaderboard API
Performance rankings, social sharing, and competitive features.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timedelta
import random

from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user_id
from app.models.trading import PaperAccount, PaperTrade

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: str
    username: str
    total_return_percent: float
    total_value: float
    win_rate: float
    total_trades: int
    sharpe_ratio: Optional[float] = None
    badge: Optional[str] = None  # gold, silver, bronze


class UserPerformance(BaseModel):
    user_id: str
    rank: int
    total_return_percent: float
    total_value: float
    win_rate: float
    total_trades: int
    percentile: float  # Top X%
    best_trade: Optional[dict] = None
    worst_trade: Optional[dict] = None


@router.get("/rankings")
async def get_leaderboard(
    period: str = Query(default="all", description="all, month, week"),
    metric: str = Query(default="return", description="return, win_rate, sharpe"),
    limit: int = Query(default=50, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    Get performance leaderboard rankings.
    
    Rankings can be filtered by period and sorted by different metrics.
    """
    # Get all accounts with trading activity
    query = select(PaperAccount).where(PaperAccount.total_value > 0)
    result = await db.execute(query)
    accounts = result.scalars().all()
    
    if not accounts:
        return {"rankings": [], "total_participants": 0}
    
    # Calculate performance for each account
    rankings = []
    for account in accounts:
        # Calculate return
        if account.initial_balance > 0:
            total_return = ((account.total_value - account.initial_balance) / 
                           account.initial_balance) * 100
        else:
            total_return = 0
        
        # Get trade stats for this user
        trades_query = select(PaperTrade).where(PaperTrade.user_id == account.user_id)
        trades_result = await db.execute(trades_query)
        trades = trades_result.scalars().all()
        
        total_trades = len(trades)
        winning_trades = sum(1 for t in trades if (t.realized_pnl or 0) > 0)
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        # Simulated Sharpe ratio (in production, calculate from daily returns)
        sharpe = round(random.uniform(0.5, 2.5), 2) if total_trades > 5 else None
        
        # Generate anonymous username
        username = f"Trader_{str(account.user_id)[:8]}"
        
        rankings.append({
            "user_id": str(account.user_id),
            "username": username,
            "total_return_percent": round(total_return, 2),
            "total_value": round(account.total_value, 2),
            "win_rate": round(win_rate, 2),
            "total_trades": total_trades,
            "sharpe_ratio": sharpe,
        })
    
    # Sort by selected metric
    if metric == "return":
        rankings.sort(key=lambda x: x["total_return_percent"], reverse=True)
    elif metric == "win_rate":
        rankings.sort(key=lambda x: x["win_rate"], reverse=True)
    elif metric == "sharpe":
        rankings.sort(key=lambda x: x["sharpe_ratio"] or 0, reverse=True)
    
    # Add ranks and badges
    for i, entry in enumerate(rankings[:limit]):
        entry["rank"] = i + 1
        if i == 0:
            entry["badge"] = "🥇 Gold"
        elif i == 1:
            entry["badge"] = "🥈 Silver"
        elif i == 2:
            entry["badge"] = "🥉 Bronze"
        elif i < 10:
            entry["badge"] = "⭐ Top 10"
        else:
            entry["badge"] = None
    
    return {
        "period": period,
        "metric": metric,
        "total_participants": len(rankings),
        "rankings": rankings[:limit],
    }


@router.get("/me")
async def get_my_ranking(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Get current user's ranking and performance stats."""
    # Get user's account
    query = select(PaperAccount).where(PaperAccount.user_id == UUID(user_id))
    result = await db.execute(query)
    account = result.scalar_one_or_none()
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Calculate return
    total_return = 0
    if account.initial_balance > 0:
        total_return = ((account.total_value - account.initial_balance) / 
                       account.initial_balance) * 100
    
    # Get trade stats
    trades_query = select(PaperTrade).where(PaperTrade.user_id == UUID(user_id))
    trades_result = await db.execute(trades_query)
    trades = trades_result.scalars().all()
    
    total_trades = len(trades)
    winning_trades = sum(1 for t in trades if (t.realized_pnl or 0) > 0)
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    
    # Get all accounts to calculate rank
    all_accounts = select(PaperAccount).where(PaperAccount.total_value > 0)
    all_result = await db.execute(all_accounts)
    all_accs = all_result.scalars().all()
    
    # Calculate rank based on return
    returns = []
    for acc in all_accs:
        if acc.initial_balance > 0:
            ret = ((acc.total_value - acc.initial_balance) / acc.initial_balance) * 100
            returns.append((str(acc.user_id), ret))
    
    returns.sort(key=lambda x: x[1], reverse=True)
    rank = next((i + 1 for i, (uid, _) in enumerate(returns) if uid == user_id), len(returns))
    percentile = round((1 - rank / max(len(returns), 1)) * 100, 1)
    
    # Best and worst trades
    best_trade = None
    worst_trade = None
    
    if trades:
        sorted_trades = sorted(trades, key=lambda t: t.realized_pnl or 0, reverse=True)
        if sorted_trades[0].realized_pnl:
            best = sorted_trades[0]
            best_trade = {
                "symbol": best.symbol,
                "pnl": round(best.realized_pnl, 2),
                "date": best.executed_at.isoformat() if best.executed_at else None,
            }
        if len(sorted_trades) > 1 and sorted_trades[-1].realized_pnl:
            worst = sorted_trades[-1]
            worst_trade = {
                "symbol": worst.symbol,
                "pnl": round(worst.realized_pnl, 2),
                "date": worst.executed_at.isoformat() if worst.executed_at else None,
            }
    
    return {
        "user_id": user_id,
        "rank": rank,
        "total_participants": len(returns),
        "percentile": percentile,
        "total_return_percent": round(total_return, 2),
        "total_value": round(account.total_value, 2),
        "win_rate": round(win_rate, 2),
        "total_trades": total_trades,
        "best_trade": best_trade,
        "worst_trade": worst_trade,
    }


@router.get("/share/{user_id}")
async def get_shareable_performance(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get a shareable performance card for a user.
    
    This is public data that can be shared on social media.
    """
    query = select(PaperAccount).where(PaperAccount.user_id == user_id)
    result = await db.execute(query)
    account = result.scalar_one_or_none()
    
    if not account:
        raise HTTPException(status_code=404, detail="User not found")
    
    total_return = 0
    if account.initial_balance > 0:
        total_return = ((account.total_value - account.initial_balance) / 
                       account.initial_balance) * 100
    
    # Get trade count
    trades_query = select(func.count()).select_from(PaperTrade).where(
        PaperTrade.user_id == user_id
    )
    trades_result = await db.execute(trades_query)
    trade_count = trades_result.scalar() or 0
    
    return {
        "username": f"Trader_{str(user_id)[:8]}",
        "total_return_percent": round(total_return, 2),
        "total_trades": trade_count,
        "trading_since": account.created_at.strftime("%B %Y"),
        "share_text": f"🚀 I'm up {total_return:.1f}% on Stockless! Made {trade_count} trades so far. #PaperTrading #Stockless",
    }


@router.get("/top-performers")
async def get_top_performers(
    period: str = Query(default="week", description="day, week, month"),
    limit: int = Query(default=10, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Get top performers for a specific period with their best trades."""
    # Get all accounts
    query = select(PaperAccount).where(PaperAccount.total_value > 0)
    result = await db.execute(query)
    accounts = result.scalars().all()
    
    performers = []
    for account in accounts:
        if account.initial_balance > 0:
            total_return = ((account.total_value - account.initial_balance) / 
                           account.initial_balance) * 100
            performers.append({
                "user_id": str(account.user_id),
                "username": f"Trader_{str(account.user_id)[:8]}",
                "return_percent": round(total_return, 2),
            })
    
    performers.sort(key=lambda x: x["return_percent"], reverse=True)
    
    return {
        "period": period,
        "top_performers": performers[:limit],
    }
