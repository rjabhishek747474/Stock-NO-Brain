"""
Stock Comparison API - New Feature
Compare multiple stocks side by side
"""
from fastapi import APIRouter, Depends, Query
from typing import List, Optional
import httpx
from pydantic import BaseModel

from app.core.config import settings

router = APIRouter(prefix="/compare", tags=["compare"])


class ComparisonRequest(BaseModel):
    symbols: List[str]


@router.get("")
async def compare_stocks(
    symbols: List[str] = Query(..., description="Stock symbols to compare (max 5)")
):
    """Compare multiple stocks side by side."""
    if len(symbols) > 5:
        symbols = symbols[:5]
    
    comparisons = []
    
    for symbol in symbols:
        # In production, fetch from market data service
        # This is mock data for demonstration
        comparisons.append({
            "symbol": symbol.upper(),
            "name": f"{symbol.upper()} Inc.",
            "price": 150.25,
            "change_percent": 1.25,
            "market_cap": 2500000000000,
            "pe_ratio": 28.5,
            "ps_ratio": 7.2,
            "revenue_growth": 0.15,
            "profit_margin": 0.22,
            "roe": 0.45,
            "debt_to_equity": 1.2,
            "dividend_yield": 0.005,
            "beta": 1.15,
            "52_week_high": 180.50,
            "52_week_low": 125.30,
            "analyst_rating": "Buy",
            "target_price": 175.00,
        })
    
    # Calculate relative rankings
    metrics = ["pe_ratio", "profit_margin", "roe", "revenue_growth"]
    rankings = {metric: {} for metric in metrics}
    
    for metric in metrics:
        sorted_stocks = sorted(comparisons, key=lambda x: x.get(metric, 0), reverse=True)
        for rank, stock in enumerate(sorted_stocks, 1):
            rankings[metric][stock["symbol"]] = rank
    
    return {
        "stocks": comparisons,
        "rankings": rankings,
    }


@router.get("/sectors")
async def compare_sectors():
    """Compare sector performance."""
    sectors = [
        {"name": "Technology", "change_ytd": 25.3, "pe_avg": 32.1, "stocks": 245},
        {"name": "Healthcare", "change_ytd": 8.5, "pe_avg": 22.4, "stocks": 180},
        {"name": "Finance", "change_ytd": 12.1, "pe_avg": 14.2, "stocks": 210},
        {"name": "Consumer", "change_ytd": 15.8, "pe_avg": 25.6, "stocks": 165},
        {"name": "Energy", "change_ytd": -5.2, "pe_avg": 10.8, "stocks": 95},
        {"name": "Industrials", "change_ytd": 11.2, "pe_avg": 21.3, "stocks": 130},
        {"name": "Utilities", "change_ytd": 3.4, "pe_avg": 18.5, "stocks": 75},
        {"name": "Real Estate", "change_ytd": -2.1, "pe_avg": 35.2, "stocks": 85},
    ]
    
    return {"sectors": sorted(sectors, key=lambda x: x["change_ytd"], reverse=True)}


@router.get("/peers/{symbol}")
async def get_peer_comparison(symbol: str):
    """Get peer comparison for a stock."""
    # In production, determine peers based on sector and market cap
    peers = {
        "AAPL": ["MSFT", "GOOGL", "META", "NVDA"],
        "MSFT": ["AAPL", "GOOGL", "AMZN", "META"],
        "GOOGL": ["META", "MSFT", "AMZN", "SNAP"],
        "AMZN": ["WMT", "TGT", "COST", "EBAY"],
        "TSLA": ["F", "GM", "RIVN", "LCID"],
    }
    
    symbol = symbol.upper()
    peer_symbols = peers.get(symbol, ["SPY", "QQQ"])
    
    # Would fetch real data in production
    peer_data = []
    for peer in peer_symbols:
        peer_data.append({
            "symbol": peer,
            "name": f"{peer} Corp",
            "price": 150.00,
            "market_cap": 1000000000000,
            "pe_ratio": 25.0,
        })
    
    return {
        "symbol": symbol,
        "peers": peer_data,
    }
