"""
Search API endpoints.
"""

from fastapi import APIRouter, Query
from typing import List, Optional
import logging

from app.services.yahoo_finance import yahoo_finance_service

router = APIRouter()
logger = logging.getLogger(__name__)


# Predefined sector list
SECTORS = [
    "Technology",
    "Healthcare",
    "Financial Services",
    "Consumer Cyclical",
    "Consumer Defensive",
    "Industrials",
    "Energy",
    "Utilities",
    "Real Estate",
    "Basic Materials",
    "Communication Services",
]

# Popular stocks by sector for quick access (US Market)
POPULAR_STOCKS = {
    "Technology": ["AAPL", "MSFT", "GOOGL", "NVDA", "META", "TSLA"],
    "Healthcare": ["JNJ", "UNH", "PFE", "ABBV", "MRK", "LLY"],
    "Financial Services": ["JPM", "BAC", "WFC", "GS", "MS", "V"],
    "Consumer Cyclical": ["AMZN", "HD", "NKE", "MCD", "SBUX", "TGT"],
    "Consumer Defensive": ["PG", "KO", "PEP", "WMT", "COST", "CL"],
    "Industrials": ["CAT", "BA", "HON", "UPS", "GE", "MMM"],
    "Energy": ["XOM", "CVX", "COP", "SLB", "EOG", "OXY"],
    "Utilities": ["NEE", "DUK", "SO", "D", "AEP", "EXC"],
    "Real Estate": ["AMT", "PLD", "CCI", "EQIX", "PSA", "SPG"],
    "Basic Materials": ["LIN", "APD", "SHW", "ECL", "DD", "NEM"],
    "Communication Services": ["GOOG", "META", "NFLX", "DIS", "CMCSA", "VZ"],
}

# Indian Stocks Database for Search
INDIAN_STOCKS = [
    {"symbol": "RELIANCE", "name": "Reliance Industries Ltd", "sector": "Energy", "exchange": "NSE"},
    {"symbol": "TCS", "name": "Tata Consultancy Services Ltd", "sector": "IT", "exchange": "NSE"},
    {"symbol": "HDFCBANK", "name": "HDFC Bank Ltd", "sector": "Banking", "exchange": "NSE"},
    {"symbol": "INFY", "name": "Infosys Ltd", "sector": "IT", "exchange": "NSE"},
    {"symbol": "ICICIBANK", "name": "ICICI Bank Ltd", "sector": "Banking", "exchange": "NSE"},
    {"symbol": "HINDUNILVR", "name": "Hindustan Unilever Ltd", "sector": "FMCG", "exchange": "NSE"},
    {"symbol": "ITC", "name": "ITC Ltd", "sector": "FMCG", "exchange": "NSE"},
    {"symbol": "SBIN", "name": "State Bank of India", "sector": "Banking", "exchange": "NSE"},
    {"symbol": "BHARTIARTL", "name": "Bharti Airtel Ltd", "sector": "Telecom", "exchange": "NSE"},
    {"symbol": "KOTAKBANK", "name": "Kotak Mahindra Bank Ltd", "sector": "Banking", "exchange": "NSE"},
    {"symbol": "LT", "name": "Larsen & Toubro Ltd", "sector": "Construction", "exchange": "NSE"},
    {"symbol": "AXISBANK", "name": "Axis Bank Ltd", "sector": "Banking", "exchange": "NSE"},
    {"symbol": "WIPRO", "name": "Wipro Ltd", "sector": "IT", "exchange": "NSE"},
    {"symbol": "ASIANPAINT", "name": "Asian Paints Ltd", "sector": "Chemicals", "exchange": "NSE"},
    {"symbol": "MARUTI", "name": "Maruti Suzuki India Ltd", "sector": "Automobile", "exchange": "NSE"},
    {"symbol": "HCLTECH", "name": "HCL Technologies Ltd", "sector": "IT", "exchange": "NSE"},
    {"symbol": "TATAMOTORS", "name": "Tata Motors Ltd", "sector": "Automobile", "exchange": "NSE"},
    {"symbol": "SUNPHARMA", "name": "Sun Pharmaceutical Industries Ltd", "sector": "Pharma", "exchange": "NSE"},
    {"symbol": "BAJFINANCE", "name": "Bajaj Finance Ltd", "sector": "Finance", "exchange": "NSE"},
    {"symbol": "TITAN", "name": "Titan Company Ltd", "sector": "Consumer Goods", "exchange": "NSE"},
    {"symbol": "ADANIENT", "name": "Adani Enterprises Ltd", "sector": "Conglomerate", "exchange": "NSE"},
    {"symbol": "ADANIPORTS", "name": "Adani Ports and SEZ Ltd", "sector": "Infrastructure", "exchange": "NSE"},
    {"symbol": "TATASTEEL", "name": "Tata Steel Ltd", "sector": "Metals", "exchange": "NSE"},
    {"symbol": "POWERGRID", "name": "Power Grid Corporation of India Ltd", "sector": "Power", "exchange": "NSE"},
    {"symbol": "NTPC", "name": "NTPC Ltd", "sector": "Power", "exchange": "NSE"},
    {"symbol": "ONGC", "name": "Oil and Natural Gas Corporation Ltd", "sector": "Oil & Gas", "exchange": "NSE"},
    {"symbol": "COALINDIA", "name": "Coal India Ltd", "sector": "Mining", "exchange": "NSE"},
    {"symbol": "JSWSTEEL", "name": "JSW Steel Ltd", "sector": "Metals", "exchange": "NSE"},
    {"symbol": "TECHM", "name": "Tech Mahindra Ltd", "sector": "IT", "exchange": "NSE"},
    {"symbol": "DRREDDY", "name": "Dr. Reddy's Laboratories Ltd", "sector": "Pharma", "exchange": "NSE"},
    {"symbol": "CIPLA", "name": "Cipla Ltd", "sector": "Pharma", "exchange": "NSE"},
    {"symbol": "DIVISLAB", "name": "Divi's Laboratories Ltd", "sector": "Pharma", "exchange": "NSE"},
    {"symbol": "BRITANNIA", "name": "Britannia Industries Ltd", "sector": "FMCG", "exchange": "NSE"},
    {"symbol": "BAJAJFINSV", "name": "Bajaj Finserv Ltd", "sector": "Finance", "exchange": "NSE"},
    {"symbol": "ULTRACEMCO", "name": "UltraTech Cement Ltd", "sector": "Cement", "exchange": "NSE"},
    {"symbol": "HEROMOTOCO", "name": "Hero MotoCorp Ltd", "sector": "Automobile", "exchange": "NSE"},
    {"symbol": "EICHERMOT", "name": "Eicher Motors Ltd", "sector": "Automobile", "exchange": "NSE"},
    {"symbol": "NESTLEIND", "name": "Nestle India Ltd", "sector": "FMCG", "exchange": "NSE"},
    {"symbol": "DABUR", "name": "Dabur India Ltd", "sector": "FMCG", "exchange": "NSE"},
    {"symbol": "HDFC", "name": "Housing Development Finance Corporation Ltd", "sector": "Finance", "exchange": "NSE"},
    {"symbol": "INDUSINDBK", "name": "IndusInd Bank Ltd", "sector": "Banking", "exchange": "NSE"},
    {"symbol": "GRASIM", "name": "Grasim Industries Ltd", "sector": "Cement", "exchange": "NSE"},
    {"symbol": "BPCL", "name": "Bharat Petroleum Corporation Ltd", "sector": "Oil & Gas", "exchange": "NSE"},
    {"symbol": "IOC", "name": "Indian Oil Corporation Ltd", "sector": "Oil & Gas", "exchange": "NSE"},
    {"symbol": "HINDALCO", "name": "Hindalco Industries Ltd", "sector": "Metals", "exchange": "NSE"},
    {"symbol": "VEDL", "name": "Vedanta Ltd", "sector": "Metals", "exchange": "NSE"},
    {"symbol": "TATACONSUM", "name": "Tata Consumer Products Ltd", "sector": "FMCG", "exchange": "NSE"},
    {"symbol": "APOLLOHOSP", "name": "Apollo Hospitals Enterprise Ltd", "sector": "Healthcare", "exchange": "NSE"},
    {"symbol": "ZOMATO", "name": "Zomato Ltd", "sector": "Internet", "exchange": "NSE"},
    {"symbol": "PAYTM", "name": "One 97 Communications Ltd", "sector": "Fintech", "exchange": "NSE"},
]


@router.get("/search")
async def search_stocks(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(10, ge=1, le=50, description="Maximum results"),
    market: Optional[str] = Query(None, description="Market filter: 'india', 'us', or None for all"),
):
    """
    Search for stocks by symbol or name.
    
    Use market='india' to search only Indian stocks (NSE/BSE).
    Use market='us' to search only US stocks.
    Leave empty to search all markets.
    """
    results = []
    query_lower = q.lower()
    
    # Search Indian stocks if market is 'india' or None
    if market is None or market.lower() == "india":
        for stock in INDIAN_STOCKS:
            if (query_lower in stock["symbol"].lower() or 
                query_lower in stock["name"].lower()):
                results.append({
                    "symbol": stock["symbol"],
                    "name": stock["name"],
                    "exchange": stock["exchange"],
                    "type": "equity",
                    "market": "india",
                    "yahoo_symbol": f"{stock['symbol']}.NS",
                    "sector": stock["sector"],
                })
    
    # Search US stocks via Yahoo Finance if market is 'us' or None
    if market is None or market.lower() == "us":
        try:
            yahoo_results = await yahoo_finance_service.search_stocks(q, limit)
            for r in yahoo_results:
                r["market"] = "us"
                results.append(r)
        except Exception as e:
            logger.error(f"Yahoo search error: {e}")
    
    # Sort: exact symbol matches first
    results.sort(key=lambda x: (
        0 if x["symbol"].lower() == query_lower else 1,
        0 if x["symbol"].lower().startswith(query_lower) else 1,
    ))
    
    return {
        "query": q,
        "market": market,
        "count": len(results[:limit]),
        "results": results[:limit],
    }


@router.get("/search/india")
async def search_indian_stocks(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(20, ge=1, le=100, description="Maximum results"),
):
    """Search for Indian stocks (NSE/BSE) by symbol or name."""
    query_lower = q.lower()
    
    results = []
    for stock in INDIAN_STOCKS:
        if (query_lower in stock["symbol"].lower() or 
            query_lower in stock["name"].lower() or
            query_lower in stock.get("sector", "").lower()):
            results.append({
                "symbol": stock["symbol"],
                "name": stock["name"],
                "exchange": stock["exchange"],
                "sector": stock["sector"],
                "yahoo_symbol": f"{stock['symbol']}.NS",
                "type": "equity",
            })
    
    # Sort by relevance
    results.sort(key=lambda x: (
        0 if x["symbol"].lower() == query_lower else 1,
        0 if x["symbol"].lower().startswith(query_lower) else 1,
        len(x["symbol"]),
    ))
    
    return {
        "query": q,
        "market": "india",
        "count": len(results[:limit]),
        "results": results[:limit],
    }


@router.get("/sectors")
async def get_sectors():
    """Get list of available sectors."""
    return {
        "sectors": [
            {
                "name": sector,
                "popular_stocks": POPULAR_STOCKS.get(sector, []),
            }
            for sector in SECTORS
        ]
    }


@router.get("/sectors/{sector}/stocks")
async def get_sector_stocks(sector: str):
    """Get popular stocks in a sector."""
    # Normalize sector name
    sector_normalized = sector.replace("-", " ").title()
    
    if sector_normalized not in SECTORS:
        # Try partial match
        for s in SECTORS:
            if sector.lower() in s.lower():
                sector_normalized = s
                break
    
    stocks = POPULAR_STOCKS.get(sector_normalized, [])
    
    if not stocks:
        return {
            "sector": sector,
            "stocks": [],
            "message": "Sector not found or no stocks available",
        }
    
    # Fetch info for each stock
    stock_data = []
    for symbol in stocks:
        info = await yahoo_finance_service.get_stock_info(symbol)
        if info:
            quote = await yahoo_finance_service.get_quote(symbol)
            stock_data.append({
                "symbol": symbol,
                "name": info.get("name"),
                "price": quote.get("price") if quote else None,
                "change_percent": quote.get("change_percent") if quote else None,
                "market_cap": info.get("market_cap"),
            })
    
    return {
        "sector": sector_normalized,
        "count": len(stock_data),
        "stocks": stock_data,
    }


@router.get("/trending")
async def get_trending_stocks():
    """Get trending/popular stocks."""
    # For now, return a curated list of popular stocks
    trending_symbols = ["AAPL", "TSLA", "NVDA", "MSFT", "GOOGL", "AMZN", "META"]
    
    stocks = []
    for symbol in trending_symbols:
        try:
            quote = await yahoo_finance_service.get_quote(symbol)
            if quote:
                # Calculate change
                if quote.get("price") and quote.get("previous_close"):
                    quote["change"] = round(quote["price"] - quote["previous_close"], 2)
                    quote["change_percent"] = round(
                        (quote["change"] / quote["previous_close"]) * 100, 2
                    )
                stocks.append(quote)
        except Exception as e:
            logger.error(f"Error fetching trending stock {symbol}: {e}")
    
    return {
        "count": len(stocks),
        "stocks": stocks,
    }

