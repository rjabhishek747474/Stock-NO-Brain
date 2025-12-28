"""
Fixed Test Suite for Market Data Service
"""
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestHealthEndpoints:
    @pytest.mark.asyncio
    async def test_health_check(self):
        from app.main import app
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    @pytest.mark.asyncio
    async def test_root_endpoint(self):
        from app.main import app
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/")
        assert response.status_code == 200


class TestStockEndpoints:
    @pytest.mark.asyncio
    async def test_get_stock_quote_mocked(self):
        """Test stock quote with mocked Yahoo Finance."""
        with patch("app.api.stocks.yahoo_finance_service") as mock_yf:
            mock_yf.get_quote = AsyncMock(return_value={
                "symbol": "AAPL", "price": 178.50, "previous_close": 176.0
            })
            
            from app.main import app
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/market/stocks/AAPL/quote")
            
            assert response.status_code == 200
            data = response.json()
            assert data["symbol"] == "AAPL"

    @pytest.mark.asyncio
    async def test_get_stock_prices_mocked(self):
        """Test historical prices."""
        with patch("app.api.stocks.yahoo_finance_service") as mock_yf:
            mock_yf.get_historical_prices = AsyncMock(return_value=[
                {"date": "2024-01-01", "open": 170, "high": 175, "low": 169, "close": 174, "volume": 50000000}
            ])
            
            from app.main import app
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/market/stocks/AAPL/prices?period=1mo")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_stock_not_found(self):
        """Test 404 for invalid stock."""
        with patch("app.api.stocks.yahoo_finance_service") as mock_yf:
            mock_yf.get_stock_info = AsyncMock(return_value=None)
            
            from app.main import app
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/market/stocks/INVALID")
            
            assert response.status_code == 404


class TestSearchEndpoints:
    @pytest.mark.asyncio
    async def test_search_stocks(self):
        """Test stock search."""
        with patch("app.api.search.yahoo_finance_service") as mock_yf:
            mock_yf.search_stocks = AsyncMock(return_value=[
                {"symbol": "AAPL", "name": "Apple Inc."}
            ])
            
            from app.main import app
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/market/search?q=apple")
            
            assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
