"""
Market indices API endpoints.
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import logging
import random
import pytz

router = APIRouter(tags=["Market"])
logger = logging.getLogger(__name__)


# Major market indices
INDICES = {
    "SPY": {"name": "S&P 500", "full_name": "Standard & Poor's 500", "exchange": "NYSE"},
    "QQQ": {"name": "NASDAQ 100", "full_name": "NASDAQ-100 Index", "exchange": "NASDAQ"},
    "DIA": {"name": "Dow Jones", "full_name": "Dow Jones Industrial Average", "exchange": "NYSE"},
    "IWM": {"name": "Russell 2000", "full_name": "Russell 2000 Index", "exchange": "NYSE"},
    "VIX": {"name": "VIX", "full_name": "CBOE Volatility Index", "exchange": "CBOE"},
}


def get_mock_index_data():
    """Generate mock index data."""
    random.seed(datetime.now().hour)  # Changes hourly
    
    base_values = {
        "SPY": 456.78,
        "QQQ": 389.45,
        "DIA": 345.67,
        "IWM": 198.23,
        "VIX": 18.45,
    }
    
    indices = []
    for symbol, info in INDICES.items():
        base = base_values[symbol]
        change = round(random.uniform(-2, 2) * base / 100, 2)
        
        indices.append({
            "symbol": symbol,
            "name": info["name"],
            "full_name": info["full_name"],
            "exchange": info["exchange"],
            "value": round(base + change, 2),
            "change": change,
            "change_percent": round(change / base * 100, 2),
            "previous_close": base,
            "open": round(base + random.uniform(-0.5, 0.5), 2),
            "high": round(base + abs(change) + random.uniform(0, 1), 2),
            "low": round(base - abs(change) - random.uniform(0, 1), 2),
            "volume": round(random.uniform(50e6, 200e6)),
            "updated_at": datetime.utcnow().isoformat(),
        })
    
    return indices


@router.get("/indices")
async def get_all_indices():
    """Get current values for all major market indices."""
    indices = get_mock_index_data()
    
    # Market breadth summary
    advancing = sum(1 for i in indices if i["change"] > 0)
    declining = len(indices) - advancing
    
    return {
        "indices": indices,
        "market_breadth": {
            "advancing": advancing,
            "declining": declining,
            "unchanged": 0,
        },
        "updated_at": datetime.utcnow().isoformat(),
    }


@router.get("/indices/{symbol}")
async def get_index(symbol: str):
    """Get detailed data for a specific index."""
    symbol = symbol.upper()
    
    if symbol not in INDICES:
        raise HTTPException(status_code=404, detail=f"Index '{symbol}' not found")
    
    indices = get_mock_index_data()
    index = next(i for i in indices if i["symbol"] == symbol)
    
    # Add historical data
    random.seed(hash(symbol))
    history = []
    base = index["value"]
    
    for i in range(30):
        day_change = random.uniform(-0.02, 0.02)
        base = base * (1 + day_change)
        history.append({
            "date": (datetime.now() - timedelta(days=29-i)).strftime("%Y-%m-%d"),
            "value": round(base, 2),
            "change_percent": round(day_change * 100, 2),
        })
    
    from datetime import timedelta
    
    index["history"] = history
    index["stats"] = {
        "52_week_high": round(index["value"] * 1.15, 2),
        "52_week_low": round(index["value"] * 0.85, 2),
        "ytd_change_percent": round(random.uniform(-5, 15), 2),
        "avg_volume": round(index["volume"] * 0.9),
    }
    
    return index


@router.get("/status")
async def get_market_status():
    """Get current market status (open/closed) with session times."""
    try:
        eastern = pytz.timezone('US/Eastern')
        now = datetime.now(eastern)
        
        # Market hours
        market_open_time = now.replace(hour=9, minute=30, second=0, microsecond=0)
        market_close_time = now.replace(hour=16, minute=0, second=0, microsecond=0)
        pre_market_open = now.replace(hour=4, minute=0, second=0, microsecond=0)
        after_hours_close = now.replace(hour=20, minute=0, second=0, microsecond=0)
        
        is_weekday = now.weekday() < 5
        
        if not is_weekday:
            status = "closed"
            session = "weekend"
        elif pre_market_open <= now < market_open_time:
            status = "pre_market"
            session = "pre_market"
        elif market_open_time <= now < market_close_time:
            status = "open"
            session = "regular"
        elif market_close_time <= now < after_hours_close:
            status = "after_hours"
            session = "after_hours"
        else:
            status = "closed"
            session = "closed"
        
        return {
            "status": status,
            "session": session,
            "is_open": status == "open",
            "current_time": now.isoformat(),
            "timezone": "US/Eastern",
            "sessions": {
                "pre_market": {"start": "04:00", "end": "09:30"},
                "regular": {"start": "09:30", "end": "16:00"},
                "after_hours": {"start": "16:00", "end": "20:00"},
            },
            "next_open": market_open_time.isoformat() if status != "open" else None,
            "next_close": market_close_time.isoformat() if status == "open" else None,
        }
    except Exception as e:
        logger.error(f"Error getting market status: {e}")
        return {
            "status": "unknown",
            "is_open": False,
            "error": str(e),
        }


@router.get("/trending")
async def get_trending_stocks():
    """Get trending/most active stocks."""
    random.seed(datetime.now().hour)
    
    trending_symbols = ["AAPL", "TSLA", "NVDA", "AMD", "MSFT", "GOOGL", "AMZN", "META", "SPY", "QQQ"]
    
    stocks = []
    for symbol in trending_symbols:
        price = round(random.uniform(100, 500), 2)
        change = round(random.uniform(-5, 8), 2)
        
        stocks.append({
            "symbol": symbol,
            "price": price,
            "change": change,
            "change_percent": round(change / price * 100, 2),
            "volume": round(random.uniform(10e6, 100e6)),
            "relative_volume": round(random.uniform(0.8, 3.0), 2),
        })
    
    # Sort by volume
    stocks.sort(key=lambda x: x["volume"], reverse=True)
    
    return {
        "trending": stocks,
        "gainers": sorted(stocks, key=lambda x: x["change_percent"], reverse=True)[:5],
        "losers": sorted(stocks, key=lambda x: x["change_percent"])[:5],
        "most_active": stocks[:5],
        "updated_at": datetime.utcnow().isoformat(),
    }


@router.post("/quotes/batch")
async def get_batch_quotes(symbols: List[str]):
    """Get quotes for multiple symbols at once."""
    if len(symbols) > 50:
        raise HTTPException(status_code=400, detail="Maximum 50 symbols per request")
    
    from app.services.yahoo_finance import yahoo_finance_service
    
    quotes = {}
    for symbol in symbols:
        try:
            quote = await yahoo_finance_service.get_quote(symbol.upper())
            if quote:
                quotes[symbol.upper()] = quote
        except Exception as e:
            logger.error(f"Error fetching {symbol}: {e}")
            quotes[symbol.upper()] = {"error": str(e)}
    
    return {
        "quotes": quotes,
        "count": len(quotes),
        "requested": len(symbols),
    }
