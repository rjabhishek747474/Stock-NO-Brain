"""
Multi-Asset Support API
Crypto trading and asset abstraction layer.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
import httpx

from app.api.deps import get_current_user_id

router = APIRouter(prefix="/assets", tags=["multi-asset"])


# Asset type definitions
ASSET_TYPES = {
    "stock": {
        "name": "Stocks",
        "trading_hours": "9:30 AM - 4:00 PM ET",
        "settlement": "T+2",
        "min_quantity": 1,
        "fractional": False,
    },
    "crypto": {
        "name": "Cryptocurrency",
        "trading_hours": "24/7",
        "settlement": "Instant",
        "min_quantity": 0.00001,
        "fractional": True,
    },
    "etf": {
        "name": "ETFs",
        "trading_hours": "9:30 AM - 4:00 PM ET",
        "settlement": "T+2",
        "min_quantity": 1,
        "fractional": True,
    },
    "option": {
        "name": "Options",
        "trading_hours": "9:30 AM - 4:00 PM ET",
        "settlement": "T+1",
        "min_quantity": 1,
        "fractional": False,
        "contract_size": 100,
    },
}

# Popular crypto symbols
CRYPTO_SYMBOLS = {
    "BTC": {"name": "Bitcoin", "symbol": "BTC", "base_price": 43500},
    "ETH": {"name": "Ethereum", "symbol": "ETH", "base_price": 2250},
    "SOL": {"name": "Solana", "symbol": "SOL", "base_price": 100},
    "XRP": {"name": "Ripple", "symbol": "XRP", "base_price": 0.62},
    "ADA": {"name": "Cardano", "symbol": "ADA", "base_price": 0.58},
    "DOGE": {"name": "Dogecoin", "symbol": "DOGE", "base_price": 0.08},
    "DOT": {"name": "Polkadot", "symbol": "DOT", "base_price": 7.50},
    "AVAX": {"name": "Avalanche", "symbol": "AVAX", "base_price": 38.00},
    "MATIC": {"name": "Polygon", "symbol": "MATIC", "base_price": 0.95},
    "LINK": {"name": "Chainlink", "symbol": "LINK", "base_price": 15.50},
}


class CryptoQuote(BaseModel):
    symbol: str
    name: str
    price: float
    change_24h: float
    change_percent_24h: float
    high_24h: float
    low_24h: float
    volume_24h: float
    market_cap: float


@router.get("/types")
async def get_asset_types():
    """Get all supported asset types and their properties."""
    return {
        "asset_types": ASSET_TYPES,
    }


@router.get("/crypto/list")
async def list_crypto_assets(
    user_id: str = Depends(get_current_user_id),
):
    """List all tradeable cryptocurrencies."""
    # Simulate price updates with small variations
    import random
    
    cryptos = []
    for symbol, info in CRYPTO_SYMBOLS.items():
        variation = random.uniform(-0.05, 0.05)
        price = info["base_price"] * (1 + variation)
        change_pct = variation * 100
        
        cryptos.append({
            "symbol": symbol,
            "name": info["name"],
            "price": round(price, 8 if price < 1 else 2),
            "change_24h": round(price * change_pct / 100, 4),
            "change_percent_24h": round(change_pct, 2),
            "icon": f"https://cryptologos.cc/logos/{info['name'].lower()}-{symbol.lower()}-logo.png",
        })
    
    return {
        "count": len(cryptos),
        "cryptos": cryptos,
    }


@router.get("/crypto/{symbol}/quote")
async def get_crypto_quote(
    symbol: str,
    user_id: str = Depends(get_current_user_id),
):
    """Get quote for a cryptocurrency."""
    symbol = symbol.upper()
    
    if symbol not in CRYPTO_SYMBOLS:
        raise HTTPException(status_code=404, detail=f"Crypto {symbol} not found")
    
    info = CRYPTO_SYMBOLS[symbol]
    
    # Simulate realistic quote
    import random
    variation = random.uniform(-0.03, 0.03)
    price = info["base_price"] * (1 + variation)
    
    return {
        "symbol": symbol,
        "name": info["name"],
        "price": round(price, 8 if price < 1 else 2),
        "change_24h": round(price * variation, 4),
        "change_percent_24h": round(variation * 100, 2),
        "high_24h": round(price * 1.02, 2),
        "low_24h": round(price * 0.98, 2),
        "volume_24h": round(random.uniform(1e9, 50e9), 0),
        "market_cap": round(price * random.uniform(1e9, 100e9), 0),
        "asset_type": "crypto",
        "tradeable": True,
        "fractional": True,
    }


@router.get("/crypto/{symbol}/chart")
async def get_crypto_chart(
    symbol: str,
    period: str = Query(default="1d", description="1h, 1d, 1w, 1m, 3m, 1y"),
    user_id: str = Depends(get_current_user_id),
):
    """Get price chart data for a cryptocurrency."""
    symbol = symbol.upper()
    
    if symbol not in CRYPTO_SYMBOLS:
        raise HTTPException(status_code=404, detail=f"Crypto {symbol} not found")
    
    info = CRYPTO_SYMBOLS[symbol]
    
    # Generate mock chart data
    import random
    
    periods_map = {
        "1h": 60,
        "1d": 288,  # 5-min candles
        "1w": 168,
        "1m": 30,
        "3m": 90,
        "1y": 365,
    }
    
    points = periods_map.get(period, 30)
    base = info["base_price"]
    
    data = []
    current = base
    for i in range(points):
        change = random.uniform(-0.02, 0.02)
        current = current * (1 + change)
        
        data.append({
            "timestamp": i,
            "open": round(current * 0.999, 4),
            "high": round(current * 1.005, 4),
            "low": round(current * 0.995, 4),
            "close": round(current, 4),
            "volume": round(random.uniform(1e6, 1e8), 0),
        })
    
    return {
        "symbol": symbol,
        "period": period,
        "data": data,
    }


@router.get("/search")
async def search_assets(
    query: str = Query(..., min_length=1),
    asset_type: Optional[str] = None,
    user_id: str = Depends(get_current_user_id),
):
    """Search across all asset types."""
    results = []
    query = query.upper()
    
    # Search crypto
    if not asset_type or asset_type == "crypto":
        for symbol, info in CRYPTO_SYMBOLS.items():
            if query in symbol or query in info["name"].upper():
                results.append({
                    "symbol": symbol,
                    "name": info["name"],
                    "type": "crypto",
                    "price": info["base_price"],
                })
    
    # For stocks, we would call the market data service
    # This is a mock for now
    if not asset_type or asset_type == "stock":
        mock_stocks = [
            {"symbol": "AAPL", "name": "Apple Inc."},
            {"symbol": "GOOGL", "name": "Alphabet Inc."},
            {"symbol": "MSFT", "name": "Microsoft Corp."},
            {"symbol": "TSLA", "name": "Tesla Inc."},
            {"symbol": "AMZN", "name": "Amazon.com Inc."},
        ]
        
        for stock in mock_stocks:
            if query in stock["symbol"] or query in stock["name"].upper():
                results.append({
                    "symbol": stock["symbol"],
                    "name": stock["name"],
                    "type": "stock",
                })
    
    return {
        "query": query,
        "count": len(results),
        "results": results[:20],
    }
