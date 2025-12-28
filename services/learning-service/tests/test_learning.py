"""
Fixed Test Suite for Learning Service
"""
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, MagicMock, patch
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

    @pytest.mark.asyncio
    async def test_root_endpoint(self):
        from app.main import app
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/")
        assert response.status_code == 200


class TestCourseEndpoints:
    @pytest.mark.asyncio
    async def test_list_courses_mocked(self):
        """Test getting all courses with mocked DB."""
        mock_course = MagicMock()
        mock_course.id = uuid4()
        mock_course.title = "Stock Basics"
        mock_course.description = "Learn fundamentals"
        mock_course.thumbnail_url = None
        mock_course.difficulty = MagicMock(value="beginner")
        mock_course.category = "basics"
        mock_course.estimated_duration = 60
        mock_course.is_premium = False
        
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_course]
        
        mock_db = AsyncMock()
        mock_db.execute = AsyncMock(return_value=mock_result)
        
        with patch("app.api.courses.get_db") as mock_get_db:
            async def mock_gen():
                yield mock_db
            mock_get_db.return_value = mock_gen()
            
            from app.main import app
            from app.core.database import get_db
            app.dependency_overrides[get_db] = lambda: mock_db
            
            try:
                transport = ASGITransport(app=app)
                async with AsyncClient(transport=transport, base_url="http://test") as client:
                    response = await client.get("/api/learning/courses")
                assert response.status_code == 200
            finally:
                app.dependency_overrides.clear()

    @pytest.mark.asyncio
    async def test_list_categories(self):
        """Test listing course categories."""
        from app.main import app
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/learning/categories")
        
        assert response.status_code == 200
        data = response.json()
        assert "categories" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
