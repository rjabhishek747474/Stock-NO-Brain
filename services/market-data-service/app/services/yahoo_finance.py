"""
Yahoo Finance service for fetching market data.
"""

import yfinance as yf
import pandas as pd
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import logging
import asyncio
from functools import lru_cache

logger = logging.getLogger(__name__)


class YahooFinanceService:
    """Service for fetching data from Yahoo Finance."""
    
    def __init__(self):
        self._cache = {}
    
    async def get_stock_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get basic stock information."""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            if not info or "symbol" not in info:
                return None
            
            return {
                "symbol": symbol.upper(),
                "name": info.get("longName") or info.get("shortName", ""),
                "sector": info.get("sector"),
                "industry": info.get("industry"),
                "exchange": info.get("exchange"),
                "currency": info.get("currency", "USD"),
                "market_cap": info.get("marketCap"),
                "country": info.get("country"),
                "website": info.get("website"),
                "description": info.get("longBusinessSummary"),
                "employees": info.get("fullTimeEmployees"),
                "logo_url": info.get("logo_url"),
            }
        except Exception as e:
            logger.error(f"Error fetching info for {symbol}: {e}")
            return None
    
    async def get_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get real-time quote for a stock."""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            if not info:
                return None
            
            # Multiple fallbacks for price - yfinance returns different keys
            price = (
                info.get("currentPrice") or 
                info.get("regularMarketPrice") or 
                info.get("ask") or 
                info.get("bid") or 
                info.get("previousClose") or
                info.get("open")
            )
            
            return {
                "symbol": symbol.upper(),
                "price": price,
                "previous_close": info.get("previousClose") or info.get("regularMarketPreviousClose"),
                "open": info.get("open") or info.get("regularMarketOpen"),
                "day_high": info.get("dayHigh") or info.get("regularMarketDayHigh"),
                "day_low": info.get("dayLow") or info.get("regularMarketDayLow"),
                "volume": info.get("volume") or info.get("regularMarketVolume"),
                "avg_volume": info.get("averageVolume"),
                "market_cap": info.get("marketCap"),
                "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
                "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
                "change": None,  # Calculated below
                "change_percent": None,
                "timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error fetching quote for {symbol}: {e}")
            return None

    
    async def get_historical_prices(
        self,
        symbol: str,
        period: str = "1y",
        interval: str = "1d",
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Get historical price data.
        
        Args:
            symbol: Stock symbol
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
        """
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                return None
            
            # Convert to list of dicts
            prices = []
            for date, row in df.iterrows():
                prices.append({
                    "date": date.isoformat(),
                    "open": round(row["Open"], 2),
                    "high": round(row["High"], 2),
                    "low": round(row["Low"], 2),
                    "close": round(row["Close"], 2),
                    "volume": int(row["Volume"]),
                })
            
            return prices
        except Exception as e:
            logger.error(f"Error fetching history for {symbol}: {e}")
            return None
    
    async def get_fundamentals(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get fundamental data for a stock."""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            if not info:
                return None
            
            return {
                "symbol": symbol.upper(),
                
                # Valuation
                "pe_ratio": info.get("trailingPE"),
                "forward_pe": info.get("forwardPE"),
                "peg_ratio": info.get("pegRatio"),
                "price_to_book": info.get("priceToBook"),
                "price_to_sales": info.get("priceToSalesTrailing12Months"),
                "enterprise_value": info.get("enterpriseValue"),
                "ev_to_revenue": info.get("enterpriseToRevenue"),
                "ev_to_ebitda": info.get("enterpriseToEbitda"),
                
                # Profitability
                "profit_margin": info.get("profitMargins"),
                "operating_margin": info.get("operatingMargins"),
                "gross_margin": info.get("grossMargins"),
                "roe": info.get("returnOnEquity"),
                "roa": info.get("returnOnAssets"),
                
                # Growth
                "revenue_growth": info.get("revenueGrowth"),
                "earnings_growth": info.get("earningsGrowth"),
                "earnings_quarterly_growth": info.get("earningsQuarterlyGrowth"),
                
                # Financial Health
                "total_debt": info.get("totalDebt"),
                "total_cash": info.get("totalCash"),
                "debt_to_equity": info.get("debtToEquity"),
                "current_ratio": info.get("currentRatio"),
                "quick_ratio": info.get("quickRatio"),
                
                # Dividends
                "dividend_yield": info.get("dividendYield"),
                "dividend_rate": info.get("dividendRate"),
                "payout_ratio": info.get("payoutRatio"),
                "ex_dividend_date": info.get("exDividendDate"),
                
                # Per Share
                "eps": info.get("trailingEps"),
                "forward_eps": info.get("forwardEps"),
                "book_value": info.get("bookValue"),
                "revenue_per_share": info.get("revenuePerShare"),
                
                # Cash Flow
                "free_cash_flow": info.get("freeCashflow"),
                "operating_cash_flow": info.get("operatingCashflow"),
                
                # Other
                "beta": info.get("beta"),
                "shares_outstanding": info.get("sharesOutstanding"),
                "float_shares": info.get("floatShares"),
                "shares_short": info.get("sharesShort"),
                "short_ratio": info.get("shortRatio"),
                
                "last_updated": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error fetching fundamentals for {symbol}: {e}")
            return None
    
    async def get_financials(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get financial statements."""
        try:
            ticker = yf.Ticker(symbol)
            
            income_stmt = ticker.income_stmt
            balance_sheet = ticker.balance_sheet
            cash_flow = ticker.cashflow
            
            def df_to_dict(df):
                if df is None or df.empty:
                    return {}
                result = {}
                for col in df.columns:
                    result[col.isoformat()] = df[col].to_dict()
                return result
            
            return {
                "symbol": symbol.upper(),
                "income_statement": df_to_dict(income_stmt),
                "balance_sheet": df_to_dict(balance_sheet),
                "cash_flow": df_to_dict(cash_flow),
            }
        except Exception as e:
            logger.error(f"Error fetching financials for {symbol}: {e}")
            return None
    
    async def search_stocks(
        self,
        query: str,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Search for stocks by name or symbol.
        
        Note: Yahoo Finance doesn't have a proper search API,
        so this uses a workaround with the Tickers class.
        """
        try:
            # Try direct symbol lookup first
            ticker = yf.Ticker(query.upper())
            info = ticker.info
            
            results = []
            
            if info and info.get("symbol"):
                results.append({
                    "symbol": info.get("symbol"),
                    "name": info.get("longName") or info.get("shortName", ""),
                    "exchange": info.get("exchange"),
                    "type": info.get("quoteType"),
                })
            
            return results[:limit]
        except Exception as e:
            logger.error(f"Error searching for {query}: {e}")
            return []
    
    async def get_recommendations(self, symbol: str) -> Optional[List[Dict[str, Any]]]:
        """Get analyst recommendations."""
        try:
            ticker = yf.Ticker(symbol)
            recs = ticker.recommendations
            
            if recs is None or recs.empty:
                return None
            
            # Get last 10 recommendations
            recs = recs.tail(10)
            
            result = []
            for date, row in recs.iterrows():
                result.append({
                    "date": date.isoformat(),
                    "firm": row.get("Firm", ""),
                    "to_grade": row.get("To Grade", ""),
                    "from_grade": row.get("From Grade", ""),
                    "action": row.get("Action", ""),
                })
            
            return result
        except Exception as e:
            logger.error(f"Error fetching recommendations for {symbol}: {e}")
            return None
    
    async def get_news(self, symbol: str) -> Optional[List[Dict[str, Any]]]:
        """Get recent news for a stock."""
        try:
            ticker = yf.Ticker(symbol)
            news = ticker.news
            
            if not news:
                return None
            
            result = []
            for item in news[:10]:
                result.append({
                    "title": item.get("title"),
                    "publisher": item.get("publisher"),
                    "link": item.get("link"),
                    "published": datetime.fromtimestamp(
                        item.get("providerPublishTime", 0)
                    ).isoformat() if item.get("providerPublishTime") else None,
                    "type": item.get("type"),
                })
            
            return result
        except Exception as e:
            logger.error(f"Error fetching news for {symbol}: {e}")
            return None


# Singleton instance
yahoo_finance_service = YahooFinanceService()
