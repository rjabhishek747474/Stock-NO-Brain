"""Screener API endpoints."""

from fastapi import APIRouter, Query
from typing import Optional, List
import httpx
import logging

from app.core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

# Prebuilt screener definitions
PREBUILT_SCREENERS = {
    "value": {
        "name": "Value Stocks",
        "description": "Low P/E, low P/B, dividend paying stocks",
        "filters": {"pe_max": 15, "pb_max": 2, "dividend_min": 0.01}
    },
    "growth": {
        "name": "Growth Stocks",
        "description": "High revenue and earnings growth",
        "filters": {"revenue_growth_min": 0.15, "earnings_growth_min": 0.15}
    },
    "dividend": {
        "name": "Dividend Champions",
        "description": "High dividend yield, sustainable payout",
        "filters": {"dividend_min": 0.03, "payout_max": 0.75}
    },
    "quality": {
        "name": "Quality Stocks",
        "description": "High ROE, low debt, strong margins",
        "filters": {"roe_min": 0.15, "debt_equity_max": 0.5, "profit_margin_min": 0.10}
    },
    "momentum": {
        "name": "Momentum Stocks",
        "description": "Strong price performance",
        "filters": {}  # Requires price data
    },
}


@router.get("/prebuilt")
async def list_prebuilt_screeners():
    """List all prebuilt screeners."""
    return {
        "screeners": [
            {"id": k, **v}
            for k, v in PREBUILT_SCREENERS.items()
        ]
    }


@router.get("/prebuilt/{screener_id}")
async def get_prebuilt_screener(screener_id: str):
    """Get a prebuilt screener with matching stocks."""
    if screener_id not in PREBUILT_SCREENERS:
        return {"error": "Screener not found"}
    
    screener = PREBUILT_SCREENERS[screener_id]
    
    # For now, return sample stocks that match the criteria
    # In production, this would query the market data service
    sample_stocks = {
        "value": ["JNJ", "PG", "KO", "PEP", "VZ"],
        "growth": ["NVDA", "TSLA", "AMD", "SHOP", "SQ"],
        "dividend": ["T", "VZ", "XOM", "CVX", "MO"],
        "quality": ["MSFT", "AAPL", "GOOGL", "V", "MA"],
        "momentum": ["NVDA", "META", "TSLA", "AMZN", "AMD"],
    }
    
    return {
        "id": screener_id,
        **screener,
        "stocks": sample_stocks.get(screener_id, []),
    }


@router.post("/filter")
async def apply_filters(
    symbols: List[str] = Query(default=["AAPL", "MSFT", "GOOGL"]),
    pe_max: Optional[float] = None,
    pe_min: Optional[float] = None,
    pb_max: Optional[float] = None,
    roe_min: Optional[float] = None,
    debt_equity_max: Optional[float] = None,
    dividend_min: Optional[float] = None,
):
    """Apply custom filters to a list of stocks."""
    # In production, fetch fundamentals from market data service
    # and filter based on criteria
    
    return {
        "filters_applied": {
            "pe_max": pe_max,
            "pe_min": pe_min,
            "pb_max": pb_max,
            "roe_min": roe_min,
            "debt_equity_max": debt_equity_max,
            "dividend_min": dividend_min,
        },
        "input_count": len(symbols),
        "results": symbols,  # Placeholder - would filter based on fundamentals
    }


@router.get("/sectors")
async def list_sectors():
    """List sectors for filtering."""
    return {
        "sectors": [
            {"id": "technology", "name": "Technology"},
            {"id": "healthcare", "name": "Healthcare"},
            {"id": "financial", "name": "Financial Services"},
            {"id": "consumer-cyclical", "name": "Consumer Cyclical"},
            {"id": "consumer-defensive", "name": "Consumer Defensive"},
            {"id": "industrials", "name": "Industrials"},
            {"id": "energy", "name": "Energy"},
            {"id": "utilities", "name": "Utilities"},
            {"id": "real-estate", "name": "Real Estate"},
            {"id": "materials", "name": "Basic Materials"},
            {"id": "communication", "name": "Communication Services"},
        ]
    }
