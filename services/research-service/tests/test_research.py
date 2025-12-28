"""
Comprehensive Test Suite for Research Service
"""
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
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
# Test Screener API
# ============================================================================

class TestScreenerEndpoints:
    """Test stock screener endpoints."""
    
    @pytest.mark.asyncio
    async def test_run_screener_with_mock(self):
        """Test running stock screener."""
        from app.main import app
        from app.api.screener import get_research_service
        
        mock_service = AsyncMock()
        mock_service.run_screener.return_value = {
            "results": [
                {"symbol": "AAPL", "name": "Apple Inc.", "score": 85, "pe_ratio": 28.5},
                {"symbol": "MSFT", "name": "Microsoft Corp", "score": 82, "pe_ratio": 32.1},
            ],
            "total": 2,
            "filters_applied": {"min_market_cap": 1000000000}
        }
        
        app.dependency_overrides[get_research_service] = lambda: mock_service
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/research/screener",
                    json={"min_market_cap": 1000000000}
                )
            
            assert response.status_code == 200
            data = response.json()
            assert "results" in data
            assert len(data["results"]) == 2
        finally:
            app.dependency_overrides.clear()
    
    @pytest.mark.asyncio
    async def test_get_prebuilt_screeners(self):
        """Test getting prebuilt screener templates."""
        from app.main import app
        from app.api.screener import get_research_service
        
        mock_service = AsyncMock()
        mock_service.get_prebuilt_screeners.return_value = [
            {"id": "value", "name": "Value Stocks", "description": "Low P/E ratio stocks"},
            {"id": "growth", "name": "Growth Stocks", "description": "High revenue growth"},
            {"id": "dividend", "name": "Dividend Champions", "description": "High yield stocks"},
        ]
        
        app.dependency_overrides[get_research_service] = lambda: mock_service
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/research/screener/prebuilt")
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3
        finally:
            app.dependency_overrides.clear()


# ============================================================================
# Test Scoring API
# ============================================================================

class TestScoringEndpoints:
    """Test stock scoring endpoints."""
    
    @pytest.mark.asyncio
    async def test_get_stock_score_with_mock(self):
        """Test getting stock score."""
        from app.main import app
        from app.api.scoring import get_research_service
        
        mock_service = AsyncMock()
        mock_service.get_score.return_value = {
            "symbol": "AAPL",
            "overall_score": 85,
            "components": {
                "value_score": 75,
                "growth_score": 90,
                "momentum_score": 85,
                "quality_score": 88,
            },
            "recommendation": "strong_buy",
            "analysis": "Apple shows strong fundamentals with excellent growth prospects.",
        }
        
        app.dependency_overrides[get_research_service] = lambda: mock_service
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/research/score/AAPL")
            
            assert response.status_code == 200
            data = response.json()
            assert data["symbol"] == "AAPL"
            assert data["overall_score"] == 85
            assert "components" in data
        finally:
            app.dependency_overrides.clear()


# ============================================================================
# Test Mind Map API
# ============================================================================

class TestMindMapEndpoints:
    """Test mind map generation endpoints."""
    
    @pytest.mark.asyncio
    async def test_generate_mind_map_with_mock(self):
        """Test generating stock mind map."""
        from app.main import app
        from app.api.mindmap import get_research_service
        
        mock_service = AsyncMock()
        mock_service.generate_mindmap.return_value = {
            "symbol": "AAPL",
            "nodes": [
                {"id": "root", "label": "AAPL", "type": "root"},
                {"id": "fundamentals", "label": "Fundamentals", "parent": "root"},
                {"id": "technicals", "label": "Technicals", "parent": "root"},
                {"id": "pe_ratio", "label": "P/E: 28.5", "parent": "fundamentals"},
            ],
            "edges": [
                {"from": "root", "to": "fundamentals"},
                {"from": "root", "to": "technicals"},
            ]
        }
        
        app.dependency_overrides[get_research_service] = lambda: mock_service
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/research/mindmap/AAPL")
            
            assert response.status_code == 200
            data = response.json()
            assert data["symbol"] == "AAPL"
            assert "nodes" in data
            assert "edges" in data
        finally:
            app.dependency_overrides.clear()


# ============================================================================
# Test Comparison API
# ============================================================================

class TestComparisonEndpoints:
    """Test stock comparison endpoints."""
    
    @pytest.mark.asyncio
    async def test_compare_stocks_with_mock(self):
        """Test comparing multiple stocks."""
        from app.main import app
        from app.api.compare import get_research_service
        
        mock_service = AsyncMock()
        mock_service.compare_stocks.return_value = {
            "stocks": [
                {
                    "symbol": "AAPL",
                    "name": "Apple Inc.",
                    "price": 178.50,
                    "pe_ratio": 28.5,
                    "market_cap": 2800000000000,
                    "revenue_growth": 0.05,
                },
                {
                    "symbol": "MSFT",
                    "name": "Microsoft Corp",
                    "price": 378.90,
                    "pe_ratio": 32.1,
                    "market_cap": 2900000000000,
                    "revenue_growth": 0.12,
                }
            ],
            "winner_by_metric": {
                "pe_ratio": "AAPL",
                "revenue_growth": "MSFT",
                "market_cap": "MSFT",
            }
        }
        
        app.dependency_overrides[get_research_service] = lambda: mock_service
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/research/compare",
                    json={"symbols": ["AAPL", "MSFT"]}
                )
            
            assert response.status_code == 200
            data = response.json()
            assert len(data["stocks"]) == 2
            assert "winner_by_metric" in data
        finally:
            app.dependency_overrides.clear()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
