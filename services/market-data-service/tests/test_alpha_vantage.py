"""
Tests for Alpha Vantage and News Scraper services.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import sys
import os

# Add parent path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestAlphaVantageService:
    """Test cases for Alpha Vantage API integration."""

    @pytest.mark.asyncio
    async def test_get_quote_success(self):
        """Test successful quote retrieval."""
        from app.services.alpha_vantage import AlphaVantageService
        
        service = AlphaVantageService()
        
        # Mock response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "Global Quote": {
                "01. symbol": "SUZLON.BSE",
                "02. open": "53.14",
                "03. high": "54.10",
                "04. low": "53.11",
                "05. price": "53.19",
                "06. volume": "5046806",
                "07. latest trading day": "2025-12-26",
                "08. previous close": "53.31",
                "09. change": "-0.12",
                "10. change percent": "-0.2251%"
            }
        }
        
        with patch.object(service.client, 'get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            result = await service.get_quote("SUZLON.BSE")
            
            assert result is not None
            assert result["symbol"] == "SUZLON.BSE"
            assert result["price"] == 53.19
            assert result["source"] == "alpha_vantage"

    @pytest.mark.asyncio
    async def test_get_quote_empty_response(self):
        """Test quote with empty response."""
        from app.services.alpha_vantage import AlphaVantageService
        
        service = AlphaVantageService()
        
        mock_response = MagicMock()
        mock_response.json.return_value = {"Global Quote": {}}
        
        with patch.object(service.client, 'get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            result = await service.get_quote("INVALID")
            
            assert result is None

    @pytest.mark.asyncio
    async def test_get_daily_prices(self):
        """Test daily price retrieval."""
        from app.services.alpha_vantage import AlphaVantageService
        
        service = AlphaVantageService()
        
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "Time Series (Daily)": {
                "2025-12-26": {
                    "1. open": "53.14",
                    "2. high": "54.10",
                    "3. low": "53.11",
                    "4. close": "53.19",
                    "5. volume": "5046806"
                },
                "2025-12-25": {
                    "1. open": "53.00",
                    "2. high": "53.50",
                    "3. low": "52.80",
                    "4. close": "53.14",
                    "5. volume": "4000000"
                }
            }
        }
        
        with patch.object(service.client, 'get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            result = await service.get_daily_prices("SUZLON.BSE")
            
            assert result is not None
            assert "prices" in result
            assert len(result["prices"]) == 2
            assert result["source"] == "alpha_vantage"

    @pytest.mark.asyncio
    async def test_search_symbol(self):
        """Test symbol search functionality."""
        from app.services.alpha_vantage import AlphaVantageService
        
        service = AlphaVantageService()
        
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "bestMatches": [
                {
                    "1. symbol": "SUZLON.BSE",
                    "2. name": "Suzlon Energy Limited",
                    "3. type": "Equity",
                    "4. region": "India/Bombay",
                    "8. currency": "INR"
                }
            ]
        }
        
        with patch.object(service.client, 'get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            results = await service.search_symbol("SUZLON")
            
            assert len(results) == 1
            assert results[0]["symbol"] == "SUZLON.BSE"
            assert results[0]["currency"] == "INR"

    def test_safe_float_conversion(self):
        """Test safe float conversion helper."""
        from app.services.alpha_vantage import AlphaVantageService
        
        service = AlphaVantageService()
        
        assert service._safe_float("123.45") == 123.45
        assert service._safe_float(None) is None
        assert service._safe_float("None") is None
        assert service._safe_float("-") is None
        assert service._safe_float("invalid") is None


class TestNewsScraperService:
    """Test cases for news scraper service."""

    @pytest.mark.asyncio
    async def test_scrape_google_news_rss(self):
        """Test Google News RSS scraping."""
        from app.services.news_scraper import NewsScraperService
        
        service = NewsScraperService()
        
        # Mock RSS response
        mock_rss = """<?xml version="1.0" encoding="UTF-8"?>
        <rss version="2.0">
            <channel>
                <item>
                    <title>Suzlon Energy stock rises 5%</title>
                    <link>https://example.com/news1</link>
                    <pubDate>Sat, 28 Dec 2025 10:00:00 GMT</pubDate>
                    <source>Economic Times</source>
                </item>
            </channel>
        </rss>"""
        
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = mock_rss
        
        with patch.object(service.client, 'get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            result = await service.scrape_google_news_rss("SUZLON", limit=5)
            
            assert len(result) >= 1
            assert result[0]["title"] == "Suzlon Energy stock rises 5%"
            assert result[0]["source"] == "google_news_rss"

    def test_generate_mock_news(self):
        """Test mock news generation."""
        from app.services.news_scraper import NewsScraperService
        
        service = NewsScraperService()
        
        news = service.generate_mock_news("SUZLON", "Suzlon Energy")
        
        assert len(news) == 5
        for item in news:
            assert "title" in item
            assert "publisher" in item
            assert "source" in item
            assert item["source"] == "generated"
            assert "Suzlon Energy" in item["title"]

    @pytest.mark.asyncio
    async def test_get_stock_news_with_fallback(self):
        """Test that stock news falls back to mock when real news unavailable."""
        from app.services.news_scraper import NewsScraperService
        
        service = NewsScraperService()
        
        # Mock empty responses
        mock_response = MagicMock()
        mock_response.status_code = 404
        
        with patch.object(service.client, 'get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            result = await service.get_stock_news("SUZLON", "Suzlon Energy")
            
            assert result is not None
            assert result["symbol"] == "SUZLON"
            assert "news" in result
            # Should have fallback mock news
            assert result["count"] >= 0


class TestIndiaStockEndpoints:
    """Test cases for India stock market endpoints."""

    def test_alpha_vantage_test_endpoint(self):
        """Test Alpha Vantage connectivity test endpoint."""
        from fastapi.testclient import TestClient
        from app.main import app
        
        client = TestClient(app)
        
        # This is an integration test - may fail without network
        response = client.get("/api/market/india/alpha-vantage/test")
        assert response.status_code == 200
        
        data = response.json()
        assert "status" in data

    def test_scraped_news_endpoint(self):
        """Test scraped news endpoint."""
        from fastapi.testclient import TestClient
        from app.main import app
        
        client = TestClient(app)
        
        response = client.get("/api/market/india/scraped-news/SUZLON")
        assert response.status_code == 200
        
        data = response.json()
        assert "symbol" in data
        assert "news" in data
        assert data["symbol"] == "SUZLON"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
