"""
Alpha Vantage API Service for real-time stock data.
"""

import httpx
import logging
from typing import Optional, Dict, List, Any
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)

BASE_URL = "https://www.alphavantage.co/query"


class AlphaVantageService:
    """Service for fetching real-time stock data from Alpha Vantage API."""
    
    def __init__(self):
        self.api_key = settings.ALPHA_VANTAGE_API_KEY
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def get_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get real-time quote for a stock.
        For Indian stocks, use symbol like SUZLON.BSE or RELIANCE.BSE
        """
        try:
            params = {
                "function": "GLOBAL_QUOTE",
                "symbol": symbol,
                "apikey": self.api_key,
            }
            
            response = await self.client.get(BASE_URL, params=params)
            data = response.json()
            
            if "Global Quote" in data and data["Global Quote"]:
                quote = data["Global Quote"]
                return {
                    "symbol": quote.get("01. symbol", symbol),
                    "price": float(quote.get("05. price", 0)),
                    "change": float(quote.get("09. change", 0)),
                    "change_percent": float(quote.get("10. change percent", "0%").replace("%", "")),
                    "volume": int(quote.get("06. volume", 0)),
                    "previous_close": float(quote.get("08. previous close", 0)),
                    "open": float(quote.get("02. open", 0)),
                    "high": float(quote.get("03. high", 0)),
                    "low": float(quote.get("04. low", 0)),
                    "latest_trading_day": quote.get("07. latest trading day"),
                    "source": "alpha_vantage",
                    "timestamp": datetime.utcnow().isoformat(),
                }
            else:
                logger.warning(f"No quote data for {symbol}: {data}")
                return None
                
        except Exception as e:
            logger.error(f"Alpha Vantage quote error for {symbol}: {e}")
            return None
    
    async def get_daily_prices(self, symbol: str, outputsize: str = "compact") -> Optional[Dict[str, Any]]:
        """
        Get daily time series for a stock.
        outputsize: 'compact' = last 100 data points, 'full' = 20+ years
        """
        try:
            params = {
                "function": "TIME_SERIES_DAILY",
                "symbol": symbol,
                "outputsize": outputsize,
                "apikey": self.api_key,
            }
            
            response = await self.client.get(BASE_URL, params=params)
            data = response.json()
            
            if "Time Series (Daily)" in data:
                time_series = data["Time Series (Daily)"]
                prices = []
                
                for date, values in sorted(time_series.items()):
                    prices.append({
                        "date": date,
                        "open": float(values["1. open"]),
                        "high": float(values["2. high"]),
                        "low": float(values["3. low"]),
                        "close": float(values["4. close"]),
                        "volume": int(values["5. volume"]),
                    })
                
                return {
                    "symbol": symbol,
                    "prices": prices,
                    "count": len(prices),
                    "source": "alpha_vantage",
                }
            else:
                logger.warning(f"No daily data for {symbol}: {data}")
                return None
                
        except Exception as e:
            logger.error(f"Alpha Vantage daily error for {symbol}: {e}")
            return None
    
    async def get_intraday_prices(self, symbol: str, interval: str = "5min") -> Optional[Dict[str, Any]]:
        """
        Get intraday time series.
        interval: 1min, 5min, 15min, 30min, 60min
        """
        try:
            params = {
                "function": "TIME_SERIES_INTRADAY",
                "symbol": symbol,
                "interval": interval,
                "apikey": self.api_key,
            }
            
            response = await self.client.get(BASE_URL, params=params)
            data = response.json()
            
            key = f"Time Series ({interval})"
            if key in data:
                time_series = data[key]
                prices = []
                
                for timestamp, values in sorted(time_series.items()):
                    prices.append({
                        "date": timestamp,
                        "open": float(values["1. open"]),
                        "high": float(values["2. high"]),
                        "low": float(values["3. low"]),
                        "close": float(values["4. close"]),
                        "volume": int(values["5. volume"]),
                    })
                
                return {
                    "symbol": symbol,
                    "interval": interval,
                    "prices": prices,
                    "count": len(prices),
                    "source": "alpha_vantage",
                }
            else:
                logger.warning(f"No intraday data for {symbol}: {data}")
                return None
                
        except Exception as e:
            logger.error(f"Alpha Vantage intraday error for {symbol}: {e}")
            return None
    
    async def search_symbol(self, keywords: str) -> List[Dict[str, Any]]:
        """Search for symbols by keywords."""
        try:
            params = {
                "function": "SYMBOL_SEARCH",
                "keywords": keywords,
                "apikey": self.api_key,
            }
            
            response = await self.client.get(BASE_URL, params=params)
            data = response.json()
            
            if "bestMatches" in data:
                return [
                    {
                        "symbol": m["1. symbol"],
                        "name": m["2. name"],
                        "type": m["3. type"],
                        "region": m["4. region"],
                        "currency": m["8. currency"],
                    }
                    for m in data["bestMatches"]
                ]
            return []
            
        except Exception as e:
            logger.error(f"Alpha Vantage search error: {e}")
            return []
    
    async def get_company_overview(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get company fundamentals and overview."""
        try:
            params = {
                "function": "OVERVIEW",
                "symbol": symbol,
                "apikey": self.api_key,
            }
            
            response = await self.client.get(BASE_URL, params=params)
            data = response.json()
            
            if "Symbol" in data:
                return {
                    "symbol": data.get("Symbol"),
                    "name": data.get("Name"),
                    "description": data.get("Description"),
                    "exchange": data.get("Exchange"),
                    "currency": data.get("Currency"),
                    "country": data.get("Country"),
                    "sector": data.get("Sector"),
                    "industry": data.get("Industry"),
                    "market_cap": self._safe_float(data.get("MarketCapitalization")),
                    "pe_ratio": self._safe_float(data.get("PERatio")),
                    "eps": self._safe_float(data.get("EPS")),
                    "dividend_yield": self._safe_float(data.get("DividendYield")),
                    "52_week_high": self._safe_float(data.get("52WeekHigh")),
                    "52_week_low": self._safe_float(data.get("52WeekLow")),
                    "revenue": self._safe_float(data.get("RevenueTTM")),
                    "book_value": self._safe_float(data.get("BookValue")),
                }
            return None
            
        except Exception as e:
            logger.error(f"Alpha Vantage overview error for {symbol}: {e}")
            return None
    
    def _safe_float(self, value: Any) -> Optional[float]:
        """Safely convert value to float."""
        if value is None or value == "None" or value == "-":
            return None
        try:
            return float(value)
        except (ValueError, TypeError):
            return None


# Singleton instance
alpha_vantage_service = AlphaVantageService()
