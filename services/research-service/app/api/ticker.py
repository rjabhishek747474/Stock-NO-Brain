"""Ticker research API endpoints."""

from fastapi import APIRouter, HTTPException
import httpx
import logging

from app.core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


async def fetch_from_market_service(endpoint: str):
    """Fetch data from market data service."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.MARKET_SERVICE_URL}{endpoint}",
                timeout=30.0,
            )
            if response.status_code == 200:
                return response.json()
            return None
    except Exception as e:
        logger.error(f"Error fetching from market service: {e}")
        return None


@router.get("/{symbol}")
async def get_ticker_research(symbol: str):
    """Get comprehensive research data for a ticker."""
    symbol = symbol.upper()
    
    # Fetch data from market service
    stock_info = await fetch_from_market_service(f"/api/market/stocks/{symbol}")
    quote = await fetch_from_market_service(f"/api/market/stocks/{symbol}/quote")
    fundamentals = await fetch_from_market_service(f"/api/market/stocks/{symbol}/fundamentals")
    
    if not stock_info:
        raise HTTPException(status_code=404, detail=f"Stock {symbol} not found")
    
    # Calculate score
    from app.services.scoring_engine import scoring_engine
    score_data = scoring_engine.calculate_score(fundamentals or {})
    
    return {
        "symbol": symbol,
        "info": stock_info,
        "quote": quote,
        "fundamentals": fundamentals,
        "score": score_data,
    }


@router.get("/{symbol}/risks")
async def get_ticker_risks(symbol: str):
    """Get risk analysis for a ticker."""
    fundamentals = await fetch_from_market_service(f"/api/market/stocks/{symbol}/fundamentals")
    
    if not fundamentals:
        raise HTTPException(status_code=404, detail=f"Data for {symbol} not found")
    
    from app.services.mindmap_generator import mindmap_generator
    risks = mindmap_generator._identify_risks(fundamentals)
    
    return {
        "symbol": symbol.upper(),
        "risks": risks,
    }
