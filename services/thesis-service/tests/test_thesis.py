"""
Test Suite for Thesis Service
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


class TestThesisEndpoints:
    @pytest.mark.asyncio
    async def test_create_thesis_with_mock(self):
        from app.main import app
        from app.api.thesis import get_thesis_service, get_current_user_id
        
        user_id = str(uuid4())
        mock_service = AsyncMock()
        mock_service.create_thesis.return_value = {
            "id": str(uuid4()), "title": "AI Thesis", "is_active": True
        }
        
        app.dependency_overrides[get_thesis_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post("/api/thesis", json={"title": "AI Thesis"})
            assert response.status_code in [200, 201]
        finally:
            app.dependency_overrides.clear()
    
    @pytest.mark.asyncio
    async def test_get_theses_with_mock(self):
        from app.main import app
        from app.api.thesis import get_thesis_service, get_current_user_id
        
        mock_service = AsyncMock()
        mock_service.get_theses.return_value = [{"id": str(uuid4()), "title": "Test"}]
        
        app.dependency_overrides[get_thesis_service] = lambda: mock_service
        app.dependency_overrides[get_current_user_id] = lambda: str(uuid4())
        
        try:
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/thesis")
            assert response.status_code == 200
        finally:
            app.dependency_overrides.clear()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
