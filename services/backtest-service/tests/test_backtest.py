"""
Test Suite for Backtest Service
"""
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock
from uuid import uuid4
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


class TestBacktestEndpoints:
    @pytest.mark.asyncio
    async def test_run_backtest_with_mock(self):
        from app.main import app
        from app.api.backtest import get_backtest_service, get_current_user_id
        
        user_id = str(uuid4())
        mock_service = AsyncMock()
        mock_service.run_backtest.return_value = {
            "id": str(uuid4()),
            "symbol": "AAPL",
            "strategy": "moving_average",
            "start_date": "2023-01-01",
            "end_date": "2024-01-01",
            "initial_capital": 10000,
            "final_value": 12500,
            "total_return": 0.25,
            "sharpe_ratio": 1.5,
            "max_drawdown": -0.08,
            "trades_count": 24,
        }
        
        app.dependency_overrides[get_backtest_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post("/api/backtest/run", json={
                    "symbol": "AAPL",
                    "strategy": "moving_average",
                    "start_date": "2023-01-01",
                    "end_date": "2024-01-01",
                })
            assert response.status_code == 200
            data = response.json()
            assert data["total_return"] == 0.25
        finally:
            app.dependency_overrides.clear()
    
    @pytest.mark.asyncio
    async def test_get_backtest_history_with_mock(self):
        from app.main import app
        from app.api.backtest import get_backtest_service, get_current_user_id
        
        mock_service = AsyncMock()
        mock_service.get_backtests.return_value = [
            {"id": str(uuid4()), "symbol": "AAPL", "total_return": 0.25},
            {"id": str(uuid4()), "symbol": "MSFT", "total_return": 0.18},
        ]
        
        app.dependency_overrides[get_backtest_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: str(uuid4())
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/backtest/history")
            assert response.status_code == 200
        finally:
            app.dependency_overrides.clear()


class TestForecastEndpoints:
    @pytest.mark.asyncio
    async def test_monte_carlo_forecast_with_mock(self):
        from app.main import app
        from app.api.forecast import get_backtest_service, get_current_user_id
        
        mock_service = AsyncMock()
        mock_service.monte_carlo_forecast.return_value = {
            "symbol": "AAPL",
            "simulations": 1000,
            "forecast_days": 30,
            "percentiles": {
                "5th": 165.00, "25th": 172.00, "50th": 178.00,
                "75th": 185.00, "95th": 195.00
            },
            "probability_positive": 0.65,
        }
        
        app.dependency_overrides[get_backtest_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: str(uuid4())
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post("/api/backtest/forecast", json={
                    "symbol": "AAPL", "days": 30, "simulations": 1000
                })
            assert response.status_code == 200
        finally:
            app.dependency_overrides.clear()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
