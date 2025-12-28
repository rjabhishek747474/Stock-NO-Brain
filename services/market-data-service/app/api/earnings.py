"""
Earnings Calendar API - New Feature
Track upcoming and past earnings
"""
from fastapi import APIRouter, Query
from datetime import datetime, timedelta
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter(prefix="/earnings", tags=["earnings"])


class EarningsEvent(BaseModel):
    symbol: str
    company_name: str
    earnings_date: str
    time: str  # BMO (Before Market Open), AMC (After Market Close)
    eps_estimate: Optional[float]
    eps_actual: Optional[float]
    revenue_estimate: Optional[float]
    revenue_actual: Optional[float]
    surprise_percent: Optional[float]


# Mock earnings data
def generate_earnings_calendar(days_ahead: int = 7, days_behind: int = 7):
    companies = [
        ("AAPL", "Apple Inc."),
        ("MSFT", "Microsoft Corporation"),
        ("GOOGL", "Alphabet Inc."),
        ("AMZN", "Amazon.com Inc."),
        ("META", "Meta Platforms Inc."),
        ("NVDA", "NVIDIA Corporation"),
        ("TSLA", "Tesla Inc."),
        ("JPM", "JPMorgan Chase"),
        ("JNJ", "Johnson & Johnson"),
        ("V", "Visa Inc."),
    ]
    
    now = datetime.now()
    events = []
    
    import random
    random.seed(42)
    
    for i in range(-days_behind, days_ahead + 1):
        date = now + timedelta(days=i)
        # Random companies report each day
        reporting = random.sample(companies, random.randint(0, 3))
        
        for symbol, name in reporting:
            eps_est = round(random.uniform(1.0, 5.0), 2)
            eps_actual = round(eps_est * random.uniform(0.9, 1.15), 2) if i < 0 else None
            
            events.append({
                "symbol": symbol,
                "company_name": name,
                "earnings_date": date.strftime("%Y-%m-%d"),
                "time": random.choice(["BMO", "AMC"]),
                "eps_estimate": eps_est,
                "eps_actual": eps_actual,
                "revenue_estimate": round(random.uniform(10, 100), 2) * 1e9,
                "revenue_actual": round(random.uniform(10, 100), 2) * 1e9 if i < 0 else None,
                "surprise_percent": round((eps_actual - eps_est) / eps_est * 100, 2) if eps_actual else None,
            })
    
    return events


@router.get("/calendar")
async def get_earnings_calendar(
    days_ahead: int = Query(7, ge=1, le=30),
    days_behind: int = Query(7, ge=0, le=30),
):
    """Get earnings calendar."""
    events = generate_earnings_calendar(days_ahead, days_behind)
    
    # Group by date
    by_date = {}
    for event in events:
        date = event["earnings_date"]
        if date not in by_date:
            by_date[date] = []
        by_date[date].append(event)
    
    return {
        "events": events,
        "by_date": by_date,
        "total": len(events),
    }


@router.get("/upcoming")
async def get_upcoming_earnings(limit: int = 10):
    """Get upcoming earnings events."""
    events = generate_earnings_calendar(days_ahead=14, days_behind=0)
    
    # Filter future only
    today = datetime.now().strftime("%Y-%m-%d")
    upcoming = [e for e in events if e["earnings_date"] >= today]
    
    return {
        "upcoming": sorted(upcoming, key=lambda x: x["earnings_date"])[:limit],
    }


@router.get("/recent")
async def get_recent_earnings(limit: int = 10):
    """Get recent earnings results."""
    events = generate_earnings_calendar(days_ahead=0, days_behind=14)
    
    # Filter past only with results
    today = datetime.now().strftime("%Y-%m-%d")
    recent = [e for e in events if e["earnings_date"] < today and e["eps_actual"]]
    
    return {
        "recent": sorted(recent, key=lambda x: x["earnings_date"], reverse=True)[:limit],
    }


@router.get("/{symbol}")
async def get_stock_earnings(symbol: str):
    """Get earnings history for a specific stock."""
    symbol = symbol.upper()
    
    # Generate mock historical earnings
    import random
    random.seed(hash(symbol))
    
    quarters = []
    now = datetime.now()
    
    for i in range(8):  # Last 8 quarters
        quarter_date = now - timedelta(days=90 * i)
        eps_est = round(random.uniform(1.0, 5.0), 2)
        eps_actual = round(eps_est * random.uniform(0.85, 1.20), 2)
        
        quarters.append({
            "quarter": f"Q{((quarter_date.month - 1) // 3) + 1} {quarter_date.year}",
            "date": quarter_date.strftime("%Y-%m-%d"),
            "eps_estimate": eps_est,
            "eps_actual": eps_actual,
            "surprise_percent": round((eps_actual - eps_est) / eps_est * 100, 2),
        })
    
    return {
        "symbol": symbol,
        "earnings_history": quarters,
        "beat_count": sum(1 for q in quarters if q["surprise_percent"] > 0),
        "miss_count": sum(1 for q in quarters if q["surprise_percent"] < 0),
    }
