"""Mind map API endpoints."""

from fastapi import APIRouter, HTTPException
import httpx
import logging

from app.core.config import settings
from app.services.scoring_engine import scoring_engine
from app.services.mindmap_generator import mindmap_generator

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/{symbol}")
async def generate_mindmap(symbol: str):
    """Generate research mind map for a stock."""
    symbol = symbol.upper()
    
    try:
        async with httpx.AsyncClient() as client:
            # Fetch stock info
            info_resp = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}",
                timeout=30.0,
            )
            if info_resp.status_code != 200:
                raise HTTPException(status_code=404, detail=f"Stock {symbol} not found")
            stock_info = info_resp.json()
            
            # Fetch quote
            quote_resp = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}/quote",
                timeout=30.0,
            )
            quote = quote_resp.json() if quote_resp.status_code == 200 else {}
            stock_info["price"] = quote.get("price")
            
            # Fetch fundamentals
            fund_resp = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}/fundamentals",
                timeout=30.0,
            )
            fundamentals = fund_resp.json() if fund_resp.status_code == 200 else {}
            
    except httpx.RequestError as e:
        logger.error(f"Market service error: {e}")
        raise HTTPException(status_code=503, detail="Market data service unavailable")
    
    # Calculate score
    score_data = scoring_engine.calculate_score(fundamentals)
    
    # Generate mind map
    mindmap = mindmap_generator.generate(symbol, stock_info, fundamentals, score_data)
    
    return mindmap


@router.post("/{symbol}/export")
async def export_mindmap(symbol: str, format: str = "json"):
    """Export mind map (PDF export would require additional setup)."""
    mindmap = await generate_mindmap(symbol)
    
    if format == "json":
        return mindmap
    elif format == "pdf":
        # PDF generation would be implemented here
        return {"message": "PDF export not yet implemented", "mindmap": mindmap}
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")
