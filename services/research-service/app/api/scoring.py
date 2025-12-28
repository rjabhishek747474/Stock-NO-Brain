"""Scoring API endpoints."""

from fastapi import APIRouter, HTTPException
import httpx
import logging

from app.core.config import settings
from app.services.scoring_engine import scoring_engine

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/{symbol}/score")
async def get_stock_score(symbol: str):
    """Get explainable score for a stock."""
    # Fetch fundamentals from market service
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}/fundamentals",
                timeout=30.0,
            )
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail=f"Data for {symbol} not found")
            fundamentals = response.json()
    except httpx.RequestError as e:
        logger.error(f"Market service error: {e}")
        raise HTTPException(status_code=503, detail="Market data service unavailable")
    
    # Calculate score
    score_data = scoring_engine.calculate_score(fundamentals)
    
    return {
        "symbol": symbol.upper(),
        **score_data,
    }


@router.get("/{symbol}/score/details")
async def get_score_details(symbol: str):
    """Get detailed score breakdown with all explanations."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}/fundamentals",
                timeout=30.0,
            )
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail=f"Data for {symbol} not found")
            fundamentals = response.json()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Market data service unavailable")
    
    score_data = scoring_engine.calculate_score(fundamentals)
    
    # Format for detailed view
    details = []
    for category, explanations in score_data.get("explanations", {}).items():
        for exp in explanations:
            details.append({
                "category": category,
                **exp,
            })
    
    return {
        "symbol": symbol.upper(),
        "overall_score": score_data["overall_score"],
        "rating": score_data["rating"],
        "category_scores": score_data["category_scores"],
        "details": details,
    }
