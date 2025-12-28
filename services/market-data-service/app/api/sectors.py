"""
Sector performance API endpoints.
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional
from pydantic import BaseModel
import logging
import random

router = APIRouter(prefix="/sectors", tags=["Sectors"])
logger = logging.getLogger(__name__)


class SectorPerformance(BaseModel):
    name: str
    symbol: str
    change_percent: float
    ytd_percent: float
    top_stocks: List[str]


# Sector ETFs for tracking
SECTORS = {
    "technology": {"name": "Technology", "etf": "XLK", "stocks": ["AAPL", "MSFT", "NVDA", "GOOGL"]},
    "healthcare": {"name": "Healthcare", "etf": "XLV", "stocks": ["JNJ", "UNH", "PFE", "ABBV"]},
    "financials": {"name": "Financials", "etf": "XLF", "stocks": ["JPM", "BAC", "WFC", "GS"]},
    "consumer_discretionary": {"name": "Consumer Discretionary", "etf": "XLY", "stocks": ["AMZN", "TSLA", "HD", "NKE"]},
    "consumer_staples": {"name": "Consumer Staples", "etf": "XLP", "stocks": ["PG", "KO", "PEP", "COST"]},
    "energy": {"name": "Energy", "etf": "XLE", "stocks": ["XOM", "CVX", "COP", "SLB"]},
    "industrials": {"name": "Industrials", "etf": "XLI", "stocks": ["CAT", "BA", "HON", "UPS"]},
    "materials": {"name": "Materials", "etf": "XLB", "stocks": ["LIN", "APD", "SHW", "FCX"]},
    "real_estate": {"name": "Real Estate", "etf": "XLRE", "stocks": ["PLD", "AMT", "CCI", "EQIX"]},
    "utilities": {"name": "Utilities", "etf": "XLU", "stocks": ["NEE", "DUK", "SO", "D"]},
    "communication_services": {"name": "Communication Services", "etf": "XLC", "stocks": ["META", "GOOGL", "NFLX", "DIS"]},
}


def generate_sector_data():
    """Generate mock sector performance data."""
    random.seed(42)  # Consistent data
    
    sectors = []
    for key, info in SECTORS.items():
        sectors.append({
            "id": key,
            "name": info["name"],
            "etf": info["etf"],
            "change_percent": round(random.uniform(-3, 4), 2),
            "ytd_percent": round(random.uniform(-10, 25), 2),
            "week_percent": round(random.uniform(-5, 5), 2),
            "month_percent": round(random.uniform(-8, 12), 2),
            "top_stocks": info["stocks"],
            "market_cap": f"${round(random.uniform(500, 2000), 1)}B",
        })
    
    return sorted(sectors, key=lambda x: x["change_percent"], reverse=True)


@router.get("")
async def get_all_sectors():
    """Get performance summary for all market sectors."""
    sectors = generate_sector_data()
    
    # Calculate market summary
    avg_change = sum(s["change_percent"] for s in sectors) / len(sectors)
    best = max(sectors, key=lambda x: x["change_percent"])
    worst = min(sectors, key=lambda x: x["change_percent"])
    
    return {
        "sectors": sectors,
        "summary": {
            "average_change": round(avg_change, 2),
            "best_sector": {"name": best["name"], "change": best["change_percent"]},
            "worst_sector": {"name": worst["name"], "change": worst["change_percent"]},
        },
        "count": len(sectors),
    }


@router.get("/heatmap")
async def get_sector_heatmap():
    """Get sector heatmap data for visualization."""
    sectors = generate_sector_data()
    
    heatmap = []
    for sector in sectors:
        for stock in sector["top_stocks"]:
            heatmap.append({
                "sector": sector["name"],
                "symbol": stock,
                "change_percent": round(random.uniform(-5, 5), 2),
                "market_cap": round(random.uniform(100, 1500), 1),
            })
    
    return {
        "heatmap": heatmap,
        "sectors": [s["name"] for s in sectors],
    }


@router.get("/{sector_id}")
async def get_sector(sector_id: str):
    """Get detailed information for a specific sector."""
    sector_id = sector_id.lower().replace("-", "_").replace(" ", "_")
    
    if sector_id not in SECTORS:
        raise HTTPException(status_code=404, detail=f"Sector '{sector_id}' not found")
    
    info = SECTORS[sector_id]
    random.seed(hash(sector_id))
    
    # Generate detailed stock performance
    stocks = []
    for symbol in info["stocks"]:
        stocks.append({
            "symbol": symbol,
            "price": round(random.uniform(50, 500), 2),
            "change_percent": round(random.uniform(-5, 5), 2),
            "volume": f"{round(random.uniform(1, 50), 1)}M",
            "market_cap": f"${round(random.uniform(100, 2000), 1)}B",
        })
    
    return {
        "id": sector_id,
        "name": info["name"],
        "etf": info["etf"],
        "change_percent": round(random.uniform(-3, 4), 2),
        "ytd_percent": round(random.uniform(-10, 25), 2),
        "stocks": sorted(stocks, key=lambda x: x["change_percent"], reverse=True),
        "description": f"The {info['name']} sector includes companies engaged in {info['name'].lower()}-related activities.",
    }


@router.get("/{sector_id}/stocks")
async def get_sector_stocks(sector_id: str, sort_by: str = "change_percent"):
    """Get all stocks in a sector with detailed performance."""
    sector_id = sector_id.lower().replace("-", "_").replace(" ", "_")
    
    if sector_id not in SECTORS:
        raise HTTPException(status_code=404, detail=f"Sector '{sector_id}' not found")
    
    info = SECTORS[sector_id]
    random.seed(hash(sector_id) + 1)
    
    # Extended stock list
    extended_stocks = info["stocks"] + [f"{s}2" for s in info["stocks"][:2]]
    
    stocks = []
    for symbol in extended_stocks:
        stocks.append({
            "symbol": symbol.replace("2", ""),
            "name": f"{symbol} Corporation",
            "price": round(random.uniform(50, 500), 2),
            "change": round(random.uniform(-10, 15), 2),
            "change_percent": round(random.uniform(-5, 5), 2),
            "volume": round(random.uniform(1e6, 50e6)),
            "avg_volume": round(random.uniform(1e6, 30e6)),
            "market_cap": round(random.uniform(100e9, 2000e9)),
            "pe_ratio": round(random.uniform(10, 40), 2),
        })
    
    # Sort by requested field
    if sort_by in ["change_percent", "price", "market_cap"]:
        stocks.sort(key=lambda x: x.get(sort_by, 0), reverse=True)
    
    return {
        "sector": info["name"],
        "stocks": stocks,
        "count": len(stocks),
    }
