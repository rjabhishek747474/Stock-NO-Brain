"""
Stock data API endpoints.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
import logging

from app.services.yahoo_finance import yahoo_finance_service

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/stocks/{symbol}")
async def get_stock(symbol: str):
    """Get stock information by symbol."""
    data = await yahoo_finance_service.get_stock_info(symbol.upper())
    
    if data is None:
        raise HTTPException(status_code=404, detail=f"Stock {symbol} not found")
    
    return data


@router.get("/stocks/{symbol}/quote")
async def get_stock_quote(symbol: str):
    """Get real-time quote for a stock."""
    quote = await yahoo_finance_service.get_quote(symbol.upper())
    
    if quote is None:
        raise HTTPException(status_code=404, detail=f"Quote for {symbol} not found")
    
    # Calculate change
    if quote.get("price") and quote.get("previous_close"):
        quote["change"] = round(quote["price"] - quote["previous_close"], 2)
        quote["change_percent"] = round(
            (quote["change"] / quote["previous_close"]) * 100, 2
        )
    
    return quote


@router.get("/stocks/{symbol}/prices")
async def get_stock_prices(
    symbol: str,
    period: str = Query("1y", description="Period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max"),
    interval: str = Query("1d", description="Interval: 1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo"),
):
    """Get historical price data."""
    prices = await yahoo_finance_service.get_historical_prices(
        symbol.upper(), period, interval
    )
    
    if prices is None:
        raise HTTPException(status_code=404, detail=f"Price history for {symbol} not found")
    
    return {
        "symbol": symbol.upper(),
        "period": period,
        "interval": interval,
        "count": len(prices),
        "prices": prices,
    }


@router.get("/stocks/{symbol}/chart")
async def get_stock_chart(
    symbol: str,
    period: str = Query("1y", description="Period for chart data"),
    interval: str = Query("1d", description="Data interval"),
):
    """Get chart data optimized for frontend visualization."""
    prices = await yahoo_finance_service.get_historical_prices(
        symbol.upper(), period, interval
    )
    
    if prices is None:
        raise HTTPException(status_code=404, detail=f"Chart data for {symbol} not found")
    
    # Transform for charting
    chart_data = {
        "symbol": symbol.upper(),
        "period": period,
        "interval": interval,
        "labels": [p["date"] for p in prices],
        "datasets": {
            "open": [p["open"] for p in prices],
            "high": [p["high"] for p in prices],
            "low": [p["low"] for p in prices],
            "close": [p["close"] for p in prices],
            "volume": [p["volume"] for p in prices],
        },
        "ohlc": [
            [p["date"], p["open"], p["high"], p["low"], p["close"]]
            for p in prices
        ],
    }
    
    return chart_data


@router.get("/stocks/{symbol}/news")
async def get_stock_news(symbol: str):
    """Get recent news for a stock."""
    news = await yahoo_finance_service.get_news(symbol.upper())
    
    if news is None:
        return {"symbol": symbol.upper(), "news": []}
    
    return {"symbol": symbol.upper(), "news": news}


@router.get("/stocks/{symbol}/recommendations")
async def get_stock_recommendations(symbol: str):
    """Get analyst recommendations for a stock."""
    recs = await yahoo_finance_service.get_recommendations(symbol.upper())
    
    if recs is None:
        return {"symbol": symbol.upper(), "recommendations": []}
    
    return {"symbol": symbol.upper(), "recommendations": recs}
