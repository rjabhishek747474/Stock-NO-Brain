"""
Comprehensive Test Suite for Trading Service
"""
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ============================================================================
# Test Health Endpoints
# ============================================================================

class TestHealthEndpoints:
    """Test health check endpoints."""
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test /health endpoint."""
        from app.main import app
        
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


# ============================================================================
# Test Account API
# ============================================================================

class TestAccountEndpoints:
    """Test paper trading account endpoints."""
    
    @pytest.mark.asyncio
    async def test_get_account_with_mock(self):
        """Test getting trading account."""
        from app.main import app
        from app.api.account import get_trading_service, get_current_user_id
        
        user_id = str(uuid4())
        mock_service = AsyncMock()
        mock_service.get_account.return_value = {
            "id": str(uuid4()),
            "user_id": user_id,
            "balance": 100000.00,
            "buying_power": 95000.00,
            "total_value": 115000.00,
            "day_pnl": 500.00,
            "total_pnl": 15000.00,
            "pnl_percent": 15.0,
        }
        
        app.dependency_overrides[get_trading_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/trading/account")
            
            assert response.status_code == 200
            data = response.json()
            assert data["user_id"] == user_id
            assert "balance" in data
            assert "buying_power" in data
        finally:
            app.dependency_overrides.clear()
    
    @pytest.mark.asyncio
    async def test_reset_account_with_mock(self):
        """Test resetting trading account."""
        from app.main import app
        from app.api.account import get_trading_service, get_current_user_id
        
        user_id = str(uuid4())
        mock_service = AsyncMock()
        mock_service.reset_account.return_value = {
            "success": True,
            "message": "Account reset to $100,000 virtual cash",
            "balance": 100000.00,
        }
        
        app.dependency_overrides[get_trading_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post("/api/trading/account/reset")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["balance"] == 100000.00
        finally:
            app.dependency_overrides.clear()


# ============================================================================
# Test Orders API
# ============================================================================

class TestOrderEndpoints:
    """Test order management endpoints."""
    
    @pytest.mark.asyncio
    async def test_place_order_with_mock(self):
        """Test placing a new order."""
        from app.main import app
        from app.api.orders import get_trading_service, get_current_user_id
        
        user_id = str(uuid4())
        order_id = str(uuid4())
        
        mock_service = AsyncMock()
        mock_service.place_order.return_value = {
            "id": order_id,
            "user_id": user_id,
            "symbol": "AAPL",
            "side": "buy",
            "quantity": 10,
            "order_type": "market",
            "status": "filled",
            "filled_price": 178.50,
            "filled_quantity": 10,
            "total_value": 1785.00,
            "created_at": datetime.utcnow().isoformat(),
        }
        
        app.dependency_overrides[get_trading_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/trading/orders",
                    json={
                        "symbol": "AAPL",
                        "side": "buy",
                        "quantity": 10,
                        "order_type": "market",
                    }
                )
            
            assert response.status_code == 200
            data = response.json()
            assert data["symbol"] == "AAPL"
            assert data["status"] == "filled"
        finally:
            app.dependency_overrides.clear()
    
    @pytest.mark.asyncio
    async def test_sell_order_with_mock(self):
        """Test placing a sell order."""
        from app.main import app
        from app.api.orders import get_trading_service, get_current_user_id
        
        user_id = str(uuid4())
        
        mock_service = AsyncMock()
        mock_service.place_order.return_value = {
            "id": str(uuid4()),
            "symbol": "AAPL",
            "side": "sell",
            "quantity": 5,
            "order_type": "market",
            "status": "filled",
            "filled_price": 180.00,
            "total_value": 900.00,
        }
        
        app.dependency_overrides[get_trading_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/trading/orders",
                    json={
                        "symbol": "AAPL",
                        "side": "sell",
                        "quantity": 5,
                        "order_type": "market",
                    }
                )
            
            assert response.status_code == 200
            data = response.json()
            assert data["side"] == "sell"
        finally:
            app.dependency_overrides.clear()
    
    @pytest.mark.asyncio
    async def test_get_order_history_with_mock(self):
        """Test getting order history."""
        from app.main import app
        from app.api.orders import get_trading_service, get_current_user_id
        
        user_id = str(uuid4())
        
        mock_service = AsyncMock()
        mock_service.get_orders.return_value = [
            {
                "id": str(uuid4()),
                "symbol": "AAPL",
                "side": "buy",
                "quantity": 10,
                "status": "filled",
                "filled_price": 178.50,
                "created_at": datetime.utcnow().isoformat(),
            },
            {
                "id": str(uuid4()),
                "symbol": "MSFT",
                "side": "buy",
                "quantity": 5,
                "status": "filled",
                "filled_price": 378.90,
                "created_at": datetime.utcnow().isoformat(),
            },
        ]
        
        app.dependency_overrides[get_trading_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/trading/orders")
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
        finally:
            app.dependency_overrides.clear()


# ============================================================================
# Test Positions API
# ============================================================================

class TestPositionEndpoints:
    """Test position management endpoints."""
    
    @pytest.mark.asyncio
    async def test_get_positions_with_mock(self):
        """Test getting positions."""
        from app.main import app
        from app.api.positions import get_trading_service, get_current_user_id
        
        user_id = str(uuid4())
        
        mock_service = AsyncMock()
        mock_service.get_positions.return_value = [
            {
                "symbol": "AAPL",
                "quantity": 10,
                "avg_cost": 175.00,
                "current_price": 178.50,
                "market_value": 1785.00,
                "unrealized_pnl": 35.00,
                "unrealized_pnl_percent": 2.0,
            },
            {
                "symbol": "MSFT",
                "quantity": 5,
                "avg_cost": 370.00,
                "current_price": 378.90,
                "market_value": 1894.50,
                "unrealized_pnl": 44.50,
                "unrealized_pnl_percent": 2.4,
            },
        ]
        
        app.dependency_overrides[get_trading_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/trading/positions")
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["symbol"] == "AAPL"
        finally:
            app.dependency_overrides.clear()


# ============================================================================
# Test Analytics API
# ============================================================================

class TestAnalyticsEndpoints:
    """Test portfolio analytics endpoints."""
    
    @pytest.mark.asyncio
    async def test_get_portfolio_summary_with_mock(self):
        """Test getting portfolio analytics summary."""
        from app.main import app
        from app.api.analytics import get_trading_service, get_current_user_id
        
        user_id = str(uuid4())
        
        mock_service = AsyncMock()
        mock_service.get_portfolio_summary.return_value = {
            "total_value": 115000.00,
            "cash_balance": 95000.00,
            "positions_value": 20000.00,
            "total_pnl": 5000.00,
            "total_pnl_percent": 5.0,
            "day_pnl": 150.00,
            "day_pnl_percent": 0.15,
            "best_performer": {"symbol": "AAPL", "pnl_percent": 8.5},
            "worst_performer": {"symbol": "GOOGL", "pnl_percent": -2.1},
        }
        
        app.dependency_overrides[get_trading_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/trading/analytics/summary")
            
            assert response.status_code == 200
            data = response.json()
            assert "total_value" in data
            assert "total_pnl" in data
        finally:
            app.dependency_overrides.clear()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
