"""
Gamification API
Badges, XP, levels, and achievements to boost engagement.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
from uuid import UUID
from datetime import datetime
from enum import Enum

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user_id
from app.models.trading import PaperAccount, PaperTrade, PaperOrder, PaperPosition
from app.models.gamification import UserProgress, UserBadge, UserAchievement

router = APIRouter(prefix="/gamification", tags=["gamification"])


# Badge definitions
BADGES = {
    # Trading milestones
    "first_trade": {
        "id": "first_trade",
        "name": "First Steps",
        "description": "Complete your first trade",
        "icon": "🎯",
        "xp": 50,
        "category": "milestone",
    },
    "ten_trades": {
        "id": "ten_trades",
        "name": "Getting Started",
        "description": "Complete 10 trades",
        "icon": "📈",
        "xp": 100,
        "category": "milestone",
    },
    "hundred_trades": {
        "id": "hundred_trades",
        "name": "Active Trader",
        "description": "Complete 100 trades",
        "icon": "🔥",
        "xp": 500,
        "category": "milestone",
    },
    "thousand_trades": {
        "id": "thousand_trades",
        "name": "Trading Legend",
        "description": "Complete 1000 trades",
        "icon": "👑",
        "xp": 2000,
        "category": "milestone",
    },
    
    # Profit achievements
    "first_profit": {
        "id": "first_profit",
        "name": "In The Green",
        "description": "Make your first profitable trade",
        "icon": "💰",
        "xp": 75,
        "category": "profit",
    },
    "ten_percent_up": {
        "id": "ten_percent_up",
        "name": "Double Digits",
        "description": "Achieve 10% portfolio return",
        "icon": "📊",
        "xp": 200,
        "category": "profit",
    },
    "fifty_percent_up": {
        "id": "fifty_percent_up",
        "name": "Half Way There",
        "description": "Achieve 50% portfolio return",
        "icon": "🚀",
        "xp": 500,
        "category": "profit",
    },
    "double_money": {
        "id": "double_money",
        "name": "Money Doubler",
        "description": "Double your initial portfolio",
        "icon": "💎",
        "xp": 1000,
        "category": "profit",
    },
    
    # Streak achievements
    "winning_streak_3": {
        "id": "winning_streak_3",
        "name": "Hot Hand",
        "description": "3 profitable trades in a row",
        "icon": "🔥",
        "xp": 100,
        "category": "streak",
    },
    "winning_streak_5": {
        "id": "winning_streak_5",
        "name": "On Fire",
        "description": "5 profitable trades in a row",
        "icon": "⚡",
        "xp": 250,
        "category": "streak",
    },
    "winning_streak_10": {
        "id": "winning_streak_10",
        "name": "Unstoppable",
        "description": "10 profitable trades in a row",
        "icon": "🌟",
        "xp": 750,
        "category": "streak",
    },
    
    # Discipline badges
    "stop_loss_hero": {
        "id": "stop_loss_hero",
        "name": "Risk Manager",
        "description": "Use stop-loss on 10 trades",
        "icon": "🛡️",
        "xp": 150,
        "category": "discipline",
    },
    "diversified": {
        "id": "diversified",
        "name": "Diversified",
        "description": "Hold 5+ different stocks",
        "icon": "🎨",
        "xp": 100,
        "category": "discipline",
    },
    "journal_keeper": {
        "id": "journal_keeper",
        "name": "Journal Keeper",
        "description": "Write 10 journal entries",
        "icon": "📝",
        "xp": 150,
        "category": "discipline",
    },
    
    # Learning badges
    "student": {
        "id": "student",
        "name": "Student",
        "description": "Complete 3 learning modules",
        "icon": "📚",
        "xp": 100,
        "category": "learning",
    },
    "scholar": {
        "id": "scholar",
        "name": "Scholar",
        "description": "Complete all learning modules",
        "icon": "🎓",
        "xp": 500,
        "category": "learning",
    },
}

# Level definitions (XP thresholds)
LEVELS = [
    {"level": 1, "name": "Newbie", "min_xp": 0, "icon": "🌱"},
    {"level": 2, "name": "Apprentice", "min_xp": 100, "icon": "📈"},
    {"level": 3, "name": "Trader", "min_xp": 300, "icon": "💹"},
    {"level": 4, "name": "Investor", "min_xp": 600, "icon": "📊"},
    {"level": 5, "name": "Pro Trader", "min_xp": 1000, "icon": "⭐"},
    {"level": 6, "name": "Expert", "min_xp": 1500, "icon": "🌟"},
    {"level": 7, "name": "Master", "min_xp": 2200, "icon": "💎"},
    {"level": 8, "name": "Elite", "min_xp": 3000, "icon": "👑"},
    {"level": 9, "name": "Legend", "min_xp": 4000, "icon": "🏆"},
    {"level": 10, "name": "Trading God", "min_xp": 5500, "icon": "⚡"},
]


def get_level_for_xp(xp: int) -> dict:
    """Get the level info for a given XP amount."""
    current_level = LEVELS[0]
    next_level = LEVELS[1] if len(LEVELS) > 1 else None
    
    for i, level in enumerate(LEVELS):
        if xp >= level["min_xp"]:
            current_level = level
            next_level = LEVELS[i + 1] if i + 1 < len(LEVELS) else None
    
    return {
        "current": current_level,
        "next": next_level,
        "xp_to_next": next_level["min_xp"] - xp if next_level else 0,
        "progress_percent": (
            ((xp - current_level["min_xp"]) / 
             (next_level["min_xp"] - current_level["min_xp"]) * 100)
            if next_level else 100
        ),
    }


@router.get("/profile")
async def get_gamification_profile(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Get user's gamification profile with level, XP, and badges."""
    # Get or create progress
    query = select(UserProgress).where(UserProgress.user_id == UUID(user_id))
    result = await db.execute(query)
    progress = result.scalar_one_or_none()
    
    if not progress:
        # Create new progress
        progress = UserProgress(user_id=UUID(user_id), xp=0)
        db.add(progress)
        await db.commit()
        await db.refresh(progress)
    
    # Get badges
    badges_query = select(UserBadge).where(UserBadge.user_id == UUID(user_id))
    badges_result = await db.execute(badges_query)
    user_badges = badges_result.scalars().all()
    
    earned_badges = []
    for ub in user_badges:
        badge_info = BADGES.get(ub.badge_id)
        if badge_info:
            earned_badges.append({
                **badge_info,
                "earned_at": ub.earned_at.isoformat(),
            })
    
    level_info = get_level_for_xp(progress.xp)
    
    return {
        "user_id": user_id,
        "xp": progress.xp,
        "level": level_info["current"]["level"],
        "level_name": level_info["current"]["name"],
        "level_icon": level_info["current"]["icon"],
        "next_level": level_info["next"]["name"] if level_info["next"] else None,
        "xp_to_next_level": level_info["xp_to_next"],
        "level_progress_percent": round(level_info["progress_percent"], 1),
        "badges_earned": len(earned_badges),
        "badges_total": len(BADGES),
        "badges": earned_badges,
        "current_streak": progress.current_streak,
        "best_streak": progress.best_streak,
    }


@router.get("/badges")
async def get_all_badges(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Get all available badges with earned status."""
    # Get earned badges
    badges_query = select(UserBadge.badge_id).where(UserBadge.user_id == UUID(user_id))
    badges_result = await db.execute(badges_query)
    earned_ids = set(b[0] for b in badges_result.fetchall())
    
    all_badges = []
    for badge_id, badge_info in BADGES.items():
        all_badges.append({
            **badge_info,
            "earned": badge_id in earned_ids,
        })
    
    # Group by category
    categories = {}
    for badge in all_badges:
        cat = badge["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(badge)
    
    return {
        "total_badges": len(BADGES),
        "earned_badges": len(earned_ids),
        "categories": categories,
    }


@router.get("/levels")
async def get_level_info():
    """Get all level definitions."""
    return {
        "levels": LEVELS,
        "max_level": LEVELS[-1]["level"],
    }


@router.post("/check-achievements")
async def check_achievements(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Check and award any new achievements/badges.
    
    Call this after trades, journal entries, or learning progress.
    """
    # Get user's progress
    prog_query = select(UserProgress).where(UserProgress.user_id == UUID(user_id))
    prog_result = await db.execute(prog_query)
    progress = prog_result.scalar_one_or_none()
    
    if not progress:
        progress = UserProgress(user_id=UUID(user_id), xp=0)
        db.add(progress)
    
    # Get already earned badges
    badges_query = select(UserBadge.badge_id).where(UserBadge.user_id == UUID(user_id))
    badges_result = await db.execute(badges_query)
    earned_ids = set(b[0] for b in badges_result.fetchall())
    
    # Get trading stats
    trades_query = select(PaperTrade).where(PaperTrade.user_id == UUID(user_id))
    trades_result = await db.execute(trades_query)
    trades = trades_result.scalars().all()
    trade_count = len(trades)
    profitable_trades = sum(1 for t in trades if (t.realized_pnl or 0) > 0)
    
    # Get account
    acc_query = select(PaperAccount).where(PaperAccount.user_id == UUID(user_id))
    acc_result = await db.execute(acc_query)
    account = acc_result.scalar_one_or_none()
    
    # Get positions
    pos_query = select(PaperPosition).where(PaperPosition.user_id == UUID(user_id))
    pos_result = await db.execute(pos_query)
    positions = pos_result.scalars().all()
    
    new_badges = []
    xp_earned = 0
    
    # Check trading milestones
    if trade_count >= 1 and "first_trade" not in earned_ids:
        new_badges.append("first_trade")
    if trade_count >= 10 and "ten_trades" not in earned_ids:
        new_badges.append("ten_trades")
    if trade_count >= 100 and "hundred_trades" not in earned_ids:
        new_badges.append("hundred_trades")
    if trade_count >= 1000 and "thousand_trades" not in earned_ids:
        new_badges.append("thousand_trades")
    
    # Check profit achievements
    if profitable_trades >= 1 and "first_profit" not in earned_ids:
        new_badges.append("first_profit")
    
    if account and account.initial_balance > 0:
        return_pct = ((account.total_value - account.initial_balance) / 
                     account.initial_balance) * 100
        
        if return_pct >= 10 and "ten_percent_up" not in earned_ids:
            new_badges.append("ten_percent_up")
        if return_pct >= 50 and "fifty_percent_up" not in earned_ids:
            new_badges.append("fifty_percent_up")
        if return_pct >= 100 and "double_money" not in earned_ids:
            new_badges.append("double_money")
    
    # Check diversification
    if len(positions) >= 5 and "diversified" not in earned_ids:
        new_badges.append("diversified")
    
    # Award new badges
    for badge_id in new_badges:
        badge_info = BADGES.get(badge_id)
        if badge_info:
            user_badge = UserBadge(
                user_id=UUID(user_id),
                badge_id=badge_id,
            )
            db.add(user_badge)
            xp_earned += badge_info["xp"]
    
    # Update XP
    if xp_earned > 0:
        progress.xp += xp_earned
    
    await db.commit()
    
    # Get new level info
    level_info = get_level_for_xp(progress.xp)
    
    return {
        "new_badges": [
            {**BADGES[b], "earned": True}
            for b in new_badges if b in BADGES
        ],
        "xp_earned": xp_earned,
        "total_xp": progress.xp,
        "level": level_info["current"]["level"],
        "level_name": level_info["current"]["name"],
    }


@router.get("/leaderboard/xp")
async def get_xp_leaderboard(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """Get XP-based leaderboard."""
    query = select(UserProgress).order_by(UserProgress.xp.desc()).limit(limit)
    result = await db.execute(query)
    rankings = result.scalars().all()
    
    leaderboard = []
    for i, prog in enumerate(rankings):
        level_info = get_level_for_xp(prog.xp)
        leaderboard.append({
            "rank": i + 1,
            "user_id": str(prog.user_id),
            "username": f"Trader_{str(prog.user_id)[:8]}",
            "xp": prog.xp,
            "level": level_info["current"]["level"],
            "level_name": level_info["current"]["name"],
            "level_icon": level_info["current"]["icon"],
        })
    
    return {"leaderboard": leaderboard}
