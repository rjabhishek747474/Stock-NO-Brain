"""
Indian Stock Market API endpoints.
Supports NSE (National Stock Exchange) and BSE (Bombay Stock Exchange).
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime
import logging
import random
import pytz

from app.services.yahoo_finance import yahoo_finance_service
from app.services.alpha_vantage import alpha_vantage_service
from app.services.news_scraper import news_scraper_service

router = APIRouter(prefix="/india", tags=["Indian Market"])
logger = logging.getLogger(__name__)


# Indian Indices
INDIAN_INDICES = {
    "^NSEI": {"name": "NIFTY 50", "exchange": "NSE", "full_name": "Nifty 50 Index"},
    "^BSESN": {"name": "SENSEX", "exchange": "BSE", "full_name": "S&P BSE Sensex"},
    "^NSEBANK": {"name": "BANK NIFTY", "exchange": "NSE", "full_name": "Nifty Bank Index"},
    "^CNXIT": {"name": "NIFTY IT", "exchange": "NSE", "full_name": "Nifty IT Index"},
    "^CNXFIN": {"name": "NIFTY FIN", "exchange": "NSE", "full_name": "Nifty Financial Services"},
}

# Top Indian stocks (with Yahoo Finance suffixes)
NIFTY_50_STOCKS = [
    {"symbol": "RELIANCE.NS", "name": "Reliance Industries", "sector": "Energy"},
    {"symbol": "TCS.NS", "name": "Tata Consultancy Services", "sector": "Technology"},
    {"symbol": "HDFCBANK.NS", "name": "HDFC Bank", "sector": "Banking"},
    {"symbol": "INFY.NS", "name": "Infosys", "sector": "Technology"},
    {"symbol": "ICICIBANK.NS", "name": "ICICI Bank", "sector": "Banking"},
    {"symbol": "HINDUNILVR.NS", "name": "Hindustan Unilever", "sector": "FMCG"},
    {"symbol": "ITC.NS", "name": "ITC Limited", "sector": "FMCG"},
    {"symbol": "SBIN.NS", "name": "State Bank of India", "sector": "Banking"},
    {"symbol": "BHARTIARTL.NS", "name": "Bharti Airtel", "sector": "Telecom"},
    {"symbol": "KOTAKBANK.NS", "name": "Kotak Mahindra Bank", "sector": "Banking"},
    {"symbol": "LT.NS", "name": "Larsen & Toubro", "sector": "Construction"},
    {"symbol": "AXISBANK.NS", "name": "Axis Bank", "sector": "Banking"},
    {"symbol": "WIPRO.NS", "name": "Wipro", "sector": "Technology"},
    {"symbol": "ASIANPAINT.NS", "name": "Asian Paints", "sector": "Chemicals"},
    {"symbol": "MARUTI.NS", "name": "Maruti Suzuki", "sector": "Automobile"},
    {"symbol": "HCLTECH.NS", "name": "HCL Technologies", "sector": "Technology"},
    {"symbol": "TATAMOTORS.NS", "name": "Tata Motors", "sector": "Automobile"},
    {"symbol": "SUNPHARMA.NS", "name": "Sun Pharma", "sector": "Pharma"},
    {"symbol": "BAJFINANCE.NS", "name": "Bajaj Finance", "sector": "Finance"},
    {"symbol": "TITAN.NS", "name": "Titan Company", "sector": "Consumer Goods"},
    {"symbol": "SUZLON.NS", "name": "Suzlon Energy", "sector": "Renewable Energy"},
    {"symbol": "ADANIGREEN.NS", "name": "Adani Green Energy", "sector": "Renewable Energy"},
    {"symbol": "TATAPOWER.NS", "name": "Tata Power", "sector": "Power"},
    {"symbol": "ZOMATO.NS", "name": "Zomato", "sector": "Internet"},
    {"symbol": "PAYTM.NS", "name": "One97 Communications (Paytm)", "sector": "Fintech"},
]

# Indian market sectors
INDIAN_SECTORS = {
    "banking": {"name": "Banking & Finance", "stocks": ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "KOTAKBANK.NS", "AXISBANK.NS"]},
    "it": {"name": "Information Technology", "stocks": ["TCS.NS", "INFY.NS", "WIPRO.NS", "HCLTECH.NS", "TECHM.NS"]},
    "fmcg": {"name": "FMCG", "stocks": ["HINDUNILVR.NS", "ITC.NS", "NESTLEIND.NS", "BRITANNIA.NS", "DABUR.NS"]},
    "pharma": {"name": "Pharmaceuticals", "stocks": ["SUNPHARMA.NS", "DRREDDY.NS", "CIPLA.NS", "DIVISLAB.NS", "BIOCON.NS"]},
    "automobile": {"name": "Automobile", "stocks": ["MARUTI.NS", "TATAMOTORS.NS", "M&M.NS", "BAJAJ-AUTO.NS", "HEROMOTOCO.NS"]},
    "energy": {"name": "Energy & Oil", "stocks": ["RELIANCE.NS", "ONGC.NS", "IOC.NS", "BPCL.NS", "NTPC.NS"]},
    "metals": {"name": "Metals & Mining", "stocks": ["TATASTEEL.NS", "HINDALCO.NS", "JSWSTEEL.NS", "VEDL.NS", "COALINDIA.NS"]},
    "realty": {"name": "Real Estate", "stocks": ["DLF.NS", "GODREJPROP.NS", "OBEROIRLTY.NS", "PRESTIGE.NS", "BRIGADE.NS"]},
}


def is_indian_market_open() -> bool:
    """Check if Indian market is currently open."""
    try:
        ist = pytz.timezone('Asia/Kolkata')
        now = datetime.now(ist)
        
        # Check weekday (0=Monday, 6=Sunday)
        if now.weekday() >= 5:
            return False
        
        # Market hours: 9:15 AM - 3:30 PM IST
        market_open = now.replace(hour=9, minute=15, second=0)
        market_close = now.replace(hour=15, minute=30, second=0)
        
        return market_open <= now <= market_close
    except Exception:
        return False


@router.get("/status")
async def get_indian_market_status():
    """Get Indian market status (NSE/BSE)."""
    try:
        ist = pytz.timezone('Asia/Kolkata')
        now = datetime.now(ist)
        
        market_open_time = now.replace(hour=9, minute=15, second=0, microsecond=0)
        market_close_time = now.replace(hour=15, minute=30, second=0, microsecond=0)
        pre_market_open = now.replace(hour=9, minute=0, second=0, microsecond=0)
        
        is_weekday = now.weekday() < 5
        
        if not is_weekday:
            status = "closed"
            session = "weekend"
        elif pre_market_open <= now < market_open_time:
            status = "pre_market"
            session = "pre_open"
        elif market_open_time <= now < market_close_time:
            status = "open"
            session = "regular"
        else:
            status = "closed"
            session = "closed"
        
        return {
            "market": "India",
            "exchanges": ["NSE", "BSE"],
            "status": status,
            "session": session,
            "is_open": status == "open",
            "current_time": now.isoformat(),
            "timezone": "Asia/Kolkata",
            "sessions": {
                "pre_open": {"start": "09:00", "end": "09:15"},
                "regular": {"start": "09:15", "end": "15:30"},
            },
            "next_open": market_open_time.isoformat() if status != "open" else None,
            "next_close": market_close_time.isoformat() if status == "open" else None,
        }
    except Exception as e:
        return {"status": "unknown", "is_open": False, "error": str(e)}


@router.get("/indices")
async def get_indian_indices():
    """Get major Indian market indices (NIFTY 50, SENSEX, etc.)."""
    indices = []
    
    for symbol, info in INDIAN_INDICES.items():
        try:
            quote = await yahoo_finance_service.get_quote(symbol)
            if quote:
                indices.append({
                    "symbol": symbol,
                    "name": info["name"],
                    "full_name": info["full_name"],
                    "exchange": info["exchange"],
                    "value": quote.get("price"),
                    "change": round(quote.get("price", 0) - quote.get("previous_close", 0), 2),
                    "change_percent": quote.get("change_percent", 0),
                    "previous_close": quote.get("previous_close"),
                    "open": quote.get("open"),
                    "high": quote.get("high"),
                    "low": quote.get("low"),
                    "volume": quote.get("volume"),
                })
            else:
                # Fallback to mock data
                random.seed(hash(symbol))
                base = 22000 if "NSEI" in symbol else 72000 if "BSESN" in symbol else 48000
                change = round(random.uniform(-200, 300), 2)
                indices.append({
                    "symbol": symbol,
                    "name": info["name"],
                    "full_name": info["full_name"],
                    "exchange": info["exchange"],
                    "value": base + change,
                    "change": change,
                    "change_percent": round(change / base * 100, 2),
                    "previous_close": base,
                })
        except Exception as e:
            logger.error(f"Error fetching {symbol}: {e}")
    
    return {
        "market": "India",
        "indices": indices,
        "is_market_open": is_indian_market_open(),
        "updated_at": datetime.utcnow().isoformat(),
    }


@router.get("/nifty50")
async def get_nifty50_stocks():
    """Get NIFTY 50 constituent stocks with current prices."""
    stocks = []
    
    for stock in NIFTY_50_STOCKS[:20]:  # Limit to avoid rate limiting
        try:
            quote = await yahoo_finance_service.get_quote(stock["symbol"])
            if quote:
                stocks.append({
                    "symbol": stock["symbol"].replace(".NS", ""),
                    "yahoo_symbol": stock["symbol"],
                    "name": stock["name"],
                    "sector": stock["sector"],
                    "price": quote.get("price"),
                    "change": round(quote.get("price", 0) - quote.get("previous_close", 0), 2),
                    "change_percent": quote.get("change_percent", 0),
                    "volume": quote.get("volume"),
                    "market_cap": quote.get("market_cap"),
                })
            else:
                # Fallback mock data
                random.seed(hash(stock["symbol"]))
                price = round(random.uniform(500, 3000), 2)
                change = round(random.uniform(-50, 60), 2)
                stocks.append({
                    "symbol": stock["symbol"].replace(".NS", ""),
                    "yahoo_symbol": stock["symbol"],
                    "name": stock["name"],
                    "sector": stock["sector"],
                    "price": price,
                    "change": change,
                    "change_percent": round(change / price * 100, 2),
                })
        except Exception as e:
            logger.error(f"Error fetching {stock['symbol']}: {e}")
    
    # Sort by change percent
    stocks_sorted = sorted(stocks, key=lambda x: x.get("change_percent", 0), reverse=True)
    
    return {
        "index": "NIFTY 50",
        "stocks": stocks_sorted,
        "gainers": stocks_sorted[:5],
        "losers": stocks_sorted[-5:][::-1],
        "count": len(stocks),
        "updated_at": datetime.utcnow().isoformat(),
    }


@router.get("/sectors")
async def get_indian_sectors():
    """Get Indian market sector performance."""
    sectors = []
    
    for sector_id, info in INDIAN_SECTORS.items():
        random.seed(hash(sector_id))
        
        sectors.append({
            "id": sector_id,
            "name": info["name"],
            "change_percent": round(random.uniform(-3, 4), 2),
            "ytd_percent": round(random.uniform(-10, 30), 2),
            "top_stocks": [s.replace(".NS", "") for s in info["stocks"][:3]],
            "stocks_count": len(info["stocks"]),
        })
    
    # Sort by change
    sectors.sort(key=lambda x: x["change_percent"], reverse=True)
    
    return {
        "market": "India",
        "sectors": sectors,
        "best": sectors[0] if sectors else None,
        "worst": sectors[-1] if sectors else None,
    }


@router.get("/stocks/{symbol}")
async def get_indian_stock(symbol: str):
    """Get Indian stock data. Use symbol without suffix (e.g., RELIANCE, TCS)."""
    # Try NSE first, then BSE
    nse_symbol = f"{symbol.upper()}.NS"
    bse_symbol = f"{symbol.upper()}.BO"
    
    for yahoo_symbol in [nse_symbol, bse_symbol]:
        try:
            data = await yahoo_finance_service.get_stock_info(yahoo_symbol)
            if data:
                data["trading_symbol"] = symbol.upper()
                data["exchange"] = "NSE" if ".NS" in yahoo_symbol else "BSE"
                return data
        except Exception:
            continue
    
    raise HTTPException(status_code=404, detail=f"Stock {symbol} not found on NSE or BSE")


@router.get("/stocks/{symbol}/quote")
async def get_indian_stock_quote(symbol: str):
    """Get real-time quote for Indian stock."""
    nse_symbol = f"{symbol.upper()}.NS"
    
    quote = await yahoo_finance_service.get_quote(nse_symbol)
    
    if not quote:
        # Try BSE
        bse_symbol = f"{symbol.upper()}.BO"
        quote = await yahoo_finance_service.get_quote(bse_symbol)
    
    if not quote:
        raise HTTPException(status_code=404, detail=f"Quote for {symbol} not found")
    
    # Calculate changes
    if quote.get("price") and quote.get("previous_close"):
        quote["change"] = round(quote["price"] - quote["previous_close"], 2)
        quote["change_percent"] = round(
            (quote["change"] / quote["previous_close"]) * 100, 2
        )
    
    quote["trading_symbol"] = symbol.upper()
    quote["currency"] = "INR"
    
    return quote


@router.get("/trending")
async def get_indian_trending():
    """Get trending Indian stocks."""
    trending_stocks = [
        "RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK",
        "TATAMOTORS", "BAJFINANCE", "SBIN", "WIPRO", "ADANIENT"
    ]
    
    stocks = []
    for symbol in trending_stocks:
        random.seed(hash(symbol) + datetime.now().hour)
        price = round(random.uniform(500, 3000), 2)
        change = round(random.uniform(-5, 5), 2)
        
        stocks.append({
            "symbol": symbol,
            "price": price,
            "change_percent": change,
            "volume": round(random.uniform(1e6, 20e6)),
            "relative_volume": round(random.uniform(0.8, 2.5), 2),
        })
    
    stocks.sort(key=lambda x: x["volume"], reverse=True)
    
    return {
        "market": "India",
        "trending": stocks,
        "gainers": sorted(stocks, key=lambda x: x["change_percent"], reverse=True)[:5],
        "losers": sorted(stocks, key=lambda x: x["change_percent"])[:5],
    }


@router.get("/fii-dii")
async def get_fii_dii_data():
    """Get FII/DII (Foreign/Domestic Institutional Investors) data."""
    # Mock FII/DII data - in production, fetch from NSE
    random.seed(datetime.now().day)
    
    return {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "fii": {
            "buy_value": round(random.uniform(5000, 15000), 2),
            "sell_value": round(random.uniform(5000, 15000), 2),
            "net_value": round(random.uniform(-3000, 3000), 2),
        },
        "dii": {
            "buy_value": round(random.uniform(4000, 12000), 2),
            "sell_value": round(random.uniform(4000, 12000), 2),
            "net_value": round(random.uniform(-2000, 2000), 2),
        },
        "monthly_trend": [
            {"month": "Dec 2024", "fii_net": round(random.uniform(-5000, 5000), 2), "dii_net": round(random.uniform(-3000, 4000), 2)},
            {"month": "Nov 2024", "fii_net": round(random.uniform(-5000, 5000), 2), "dii_net": round(random.uniform(-3000, 4000), 2)},
            {"month": "Oct 2024", "fii_net": round(random.uniform(-5000, 5000), 2), "dii_net": round(random.uniform(-3000, 4000), 2)},
        ],
        "note": "Values in Crores INR",
    }


@router.get("/news")
async def get_indian_market_news(limit: int = 20):
    """Get latest Indian market news from major stocks."""
    all_news = []
    
    # Fetch news from top Indian stocks
    news_symbols = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "SBIN.NS"]
    
    for symbol in news_symbols:
        try:
            news = await yahoo_finance_service.get_news(symbol)
            if news:
                for item in news[:3]:
                    item["related_stock"] = symbol.replace(".NS", "")
                    all_news.append(item)
        except Exception as e:
            logger.error(f"Error fetching news for {symbol}: {e}")
    
    # If no news fetched, provide mock news
    if not all_news:
        import random
        random.seed(datetime.now().hour)
        
        mock_headlines = [
            ("RELIANCE", "Reliance Industries announces Q3 results, beats estimates"),
            ("TCS", "TCS bags major deal with European bank worth $500M"),
            ("HDFCBANK", "HDFC Bank reports strong loan growth in December"),
            ("INFY", "Infosys wins digital transformation deal with US retailer"),
            ("SBIN", "SBI cuts home loan rates to attract customers"),
            ("TATAMOTORS", "Tata Motors EV sales cross 50,000 units milestone"),
            ("ICICIBANK", "ICICI Bank launches new digital banking platform"),
            ("BAJFINANCE", "Bajaj Finance Q3 AUM grows 28% YoY"),
            ("WIPRO", "Wipro partners with Microsoft for cloud solutions"),
            ("ADANI", "Adani Group stocks rally on port expansion news"),
        ]
        
        for symbol, headline in mock_headlines[:limit]:
            all_news.append({
                "title": headline,
                "publisher": random.choice(["Economic Times", "Moneycontrol", "Business Standard", "Livemint"]),
                "link": f"https://economictimes.com/news/{symbol.lower()}",
                "published": datetime.now().isoformat(),
                "related_stock": symbol,
                "type": "news",
            })
    
    # Sort by date
    all_news = sorted(all_news, key=lambda x: x.get("published", ""), reverse=True)[:limit]
    
    return {
        "market": "India",
        "news": all_news,
        "count": len(all_news),
        "updated_at": datetime.utcnow().isoformat(),
    }


@router.get("/stocks/{symbol}/news")
async def get_indian_stock_news(symbol: str):
    """Get news for a specific Indian stock."""
    nse_symbol = f"{symbol.upper()}.NS"
    
    news = await yahoo_finance_service.get_news(nse_symbol)
    
    if not news:
        # Try BSE
        bse_symbol = f"{symbol.upper()}.BO"
        news = await yahoo_finance_service.get_news(bse_symbol)
    
    if not news:
        news = []
    
    return {
        "symbol": symbol.upper(),
        "exchange": "NSE",
        "news": news,
        "count": len(news),
    }


# Alpha Vantage Endpoints for Real-Time Data

@router.get("/alpha-vantage/quote/{symbol}")
async def get_alpha_vantage_quote(symbol: str):
    """
    Get real-time quote from Alpha Vantage API.
    For Indian stocks, use format like SUZLON.BSE or RELIANCE.BSE
    """
    # Alpha Vantage uses .BSE suffix for Indian stocks
    av_symbol = f"{symbol.upper()}.BSE" if not "." in symbol else symbol.upper()
    
    quote = await alpha_vantage_service.get_quote(av_symbol)
    
    if not quote:
        # Try without suffix
        quote = await alpha_vantage_service.get_quote(symbol.upper())
    
    if not quote:
        raise HTTPException(status_code=404, detail=f"No Alpha Vantage data for {symbol}")
    
    return {
        "symbol": symbol.upper(),
        "data": quote,
        "source": "alpha_vantage",
    }


@router.get("/alpha-vantage/daily/{symbol}")
async def get_alpha_vantage_daily(
    symbol: str,
    outputsize: str = Query("compact", description="compact = 100 days, full = 20+ years")
):
    """Get daily time series from Alpha Vantage."""
    av_symbol = f"{symbol.upper()}.BSE" if not "." in symbol else symbol.upper()
    
    data = await alpha_vantage_service.get_daily_prices(av_symbol, outputsize)
    
    if not data:
        # Try NSE suffix
        av_symbol = f"{symbol.upper()}.NSE"
        data = await alpha_vantage_service.get_daily_prices(av_symbol, outputsize)
    
    if not data:
        raise HTTPException(status_code=404, detail=f"No daily data for {symbol}")
    
    return data


@router.get("/alpha-vantage/intraday/{symbol}")
async def get_alpha_vantage_intraday(
    symbol: str,
    interval: str = Query("5min", description="1min, 5min, 15min, 30min, 60min")
):
    """Get intraday time series from Alpha Vantage."""
    av_symbol = f"{symbol.upper()}.BSE" if not "." in symbol else symbol.upper()
    
    data = await alpha_vantage_service.get_intraday_prices(av_symbol, interval)
    
    if not data:
        raise HTTPException(status_code=404, detail=f"No intraday data for {symbol}")
    
    return data


@router.get("/alpha-vantage/overview/{symbol}")
async def get_alpha_vantage_overview(symbol: str):
    """Get company overview/fundamentals from Alpha Vantage."""
    data = await alpha_vantage_service.get_company_overview(symbol.upper())
    
    if not data:
        raise HTTPException(status_code=404, detail=f"No company data for {symbol}")
    
    return data


@router.get("/alpha-vantage/search")
async def search_alpha_vantage(q: str = Query(..., description="Search keywords")):
    """Search for symbols using Alpha Vantage."""
    results = await alpha_vantage_service.search_symbol(q)
    
    return {
        "query": q,
        "results": results,
        "count": len(results),
    }


# Scraped News Endpoints

@router.get("/scraped-news/{symbol}")
async def get_scraped_news(
    symbol: str,
    company_name: Optional[str] = Query(None, description="Company name for better search")
):
    """
    Get news scraped from multiple Indian financial websites.
    Sources: Google News, Moneycontrol, Economic Times
    """
    # Find company name from our list if not provided
    if not company_name:
        for stock in NIFTY_50_STOCKS:
            if symbol.upper() in stock["symbol"].upper():
                company_name = stock["name"]
                break
    
    news_data = await news_scraper_service.get_stock_news(symbol, company_name)
    
    return news_data


@router.get("/alpha-vantage/test")
async def test_alpha_vantage_api():
    """Test Alpha Vantage API connectivity and key validity."""
    try:
        # Test with a popular Indian stock
        quote = await alpha_vantage_service.get_quote("SUZLON.BSE")
        
        if quote:
            return {
                "status": "success",
                "message": "Alpha Vantage API is working",
                "test_quote": quote,
            }
        else:
            # Try alternative format
            search_results = await alpha_vantage_service.search_symbol("SUZLON")
            
            return {
                "status": "partial",
                "message": "API connected but quote failed. Search working.",
                "search_results": search_results,
            }
            
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
        }
