"""
News Scraper Service for Indian stock news.
Uses RSS feeds and web scraping from multiple sources.
"""

import httpx
import logging
import re
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
from datetime import datetime
from urllib.parse import quote_plus
import random

logger = logging.getLogger(__name__)


class NewsScraperService:
    """Service for scraping stock news from various sources."""
    
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            }
        )
    
    async def scrape_google_news_rss(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Fetch news from Google News RSS feed.
        """
        news_items = []
        rss_url = f"https://news.google.com/rss/search?q={quote_plus(query)}+stock&hl=en-IN&gl=IN&ceid=IN:en"
        
        try:
            response = await self.client.get(rss_url)
            if response.status_code != 200:
                logger.warning(f"Google News RSS returned {response.status_code}")
                return []
            
            # Parse RSS XML
            root = ET.fromstring(response.text)
            
            # Find all item elements
            for item in root.findall(".//item")[:limit]:
                try:
                    title = item.find("title")
                    link = item.find("link")
                    pub_date = item.find("pubDate")
                    source = item.find("source")
                    
                    if title is not None and title.text:
                        news_items.append({
                            "title": title.text,
                            "link": link.text if link is not None else None,
                            "publisher": source.text if source is not None else "Google News",
                            "published": pub_date.text if pub_date is not None else datetime.utcnow().isoformat(),
                            "source": "google_news_rss",
                            "related_stock": query.upper(),
                        })
                except Exception as e:
                    logger.debug(f"Error parsing RSS item: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Google News RSS error: {e}")
        
        return news_items
    
    async def scrape_yahoo_finance_news(self, symbol: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Fetch news from Yahoo Finance RSS for a stock.
        """
        news_items = []
        rss_url = f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={symbol}&region=IN&lang=en-IN"
        
        try:
            response = await self.client.get(rss_url)
            if response.status_code != 200:
                logger.warning(f"Yahoo Finance RSS returned {response.status_code}")
                return []
            
            root = ET.fromstring(response.text)
            
            for item in root.findall(".//item")[:limit]:
                try:
                    title = item.find("title")
                    link = item.find("link")
                    pub_date = item.find("pubDate")
                    
                    if title is not None and title.text:
                        news_items.append({
                            "title": title.text,
                            "link": link.text if link is not None else None,
                            "publisher": "Yahoo Finance",
                            "published": pub_date.text if pub_date is not None else datetime.utcnow().isoformat(),
                            "source": "yahoo_finance_rss",
                            "related_stock": symbol.upper(),
                        })
                except Exception as e:
                    logger.debug(f"Error parsing Yahoo RSS item: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Yahoo Finance RSS error: {e}")
        
        return news_items
    
    def generate_mock_news(self, symbol: str, company_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Generate realistic mock news for a stock when real news unavailable.
        """
        company = company_name or symbol.upper()
        
        templates = [
            f"{company} stock rises on strong quarterly results expectations",
            f"{company} announces expansion plans, stock gains momentum",
            f"Analysts upgrade {company} with bullish outlook for 2025",
            f"{company} shares fall amid market volatility",
            f"Institutional investors increase stake in {company}",
            f"{company} wins major contract, stock surges",
            f"Technical analysis: {company} shows breakout pattern",
            f"{company} management optimistic about future growth",
            f"Market experts bullish on {company} for long term",
            f"{company} Q3 results beat street estimates",
        ]
        
        publishers = [
            "Economic Times", "Moneycontrol", "Business Standard",
            "Livemint", "Financial Express", "CNBC TV18"
        ]
        
        random.seed(hash(symbol + str(datetime.now().date())))
        selected = random.sample(templates, min(5, len(templates)))
        
        return [
            {
                "title": title,
                "publisher": random.choice(publishers),
                "published": datetime.utcnow().isoformat(),
                "source": "generated",
                "related_stock": symbol.upper(),
                "note": "Sample news - actual content may vary"
            }
            for title in selected
        ]
    
    async def get_stock_news(self, symbol: str, company_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get aggregated news for a stock from multiple sources.
        """
        all_news = []
        search_term = company_name or symbol
        
        # Try Google News RSS
        google_news = await self.scrape_google_news_rss(search_term, 10)
        all_news.extend(google_news)
        
        # Try Yahoo Finance RSS
        yahoo_symbol = f"{symbol}.NS" if "." not in symbol else symbol
        yahoo_news = await self.scrape_yahoo_finance_news(yahoo_symbol, 5)
        all_news.extend(yahoo_news)
        
        # If no real news found, generate mock news
        if not all_news:
            logger.info(f"No real news found for {symbol}, generating mock news")
            all_news = self.generate_mock_news(symbol, company_name)
        
        # Remove duplicates
        unique_news = []
        seen_titles = set()
        
        for item in all_news:
            title_key = item["title"].lower()[:40]
            if title_key not in seen_titles:
                seen_titles.add(title_key)
                unique_news.append(item)
        
        return {
            "symbol": symbol.upper(),
            "company": company_name,
            "news": unique_news,
            "count": len(unique_news),
            "sources": ["google_news_rss", "yahoo_finance_rss"],
            "scraped_at": datetime.utcnow().isoformat(),
        }


# Singleton instance
news_scraper_service = NewsScraperService()
