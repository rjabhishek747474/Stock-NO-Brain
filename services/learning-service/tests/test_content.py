"""
Tests for Learning Content API.
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add parent path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app


client = TestClient(app)


class TestLearningContentAPI:
    """Test cases for learning content endpoints."""

    def test_get_modules(self):
        """Test fetching all learning modules."""
        response = client.get("/api/learning/content/modules")
        assert response.status_code == 200
        
        data = response.json()
        assert "modules" in data
        assert len(data["modules"]) == 4  # basics, technical, fundamental, strategies
        
        # Verify module structure
        for module in data["modules"]:
            assert "id" in module
            assert "title" in module
            assert "subtitle" in module
            assert "description" in module
            assert "chapters_count" in module
            assert "lessons_count" in module
            assert "total_duration" in module
            assert "source" in module

    def test_get_module_basics(self):
        """Test fetching Market Basics module detail."""
        response = client.get("/api/learning/content/modules/basics")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == "basics"
        assert data["title"] == "Market Basics"
        assert "chapters" in data
        assert len(data["chapters"]) >= 1

    def test_get_module_technical(self):
        """Test fetching Technical Analysis module detail."""
        response = client.get("/api/learning/content/modules/technical")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == "technical"
        assert data["title"] == "Technical Analysis"
        assert "StockCharts" in data["source"]

    def test_get_module_fundamental(self):
        """Test fetching Fundamental Analysis module detail."""
        response = client.get("/api/learning/content/modules/fundamental")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == "fundamental"
        assert data["title"] == "Fundamental Analysis"

    def test_get_module_strategies(self):
        """Test fetching Trading Strategies module detail."""
        response = client.get("/api/learning/content/modules/strategies")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == "strategies"
        assert data["title"] == "Trading Strategies"

    def test_get_lesson_content(self):
        """Test fetching a specific lesson."""
        response = client.get("/api/learning/content/modules/basics/chapters/b1/lessons/b1-1")
        assert response.status_code == 200
        
        data = response.json()
        assert "lesson" in data
        assert data["lesson"]["id"] == "b1-1"
        assert data["lesson"]["title"] == "What is a Stock?"
        assert "content" in data["lesson"]
        assert "quiz" in data["lesson"]

    def test_lesson_has_quiz(self):
        """Test that lesson includes quiz questions."""
        response = client.get("/api/learning/content/modules/basics/chapters/b1/lessons/b1-1")
        data = response.json()
        
        quiz = data["lesson"]["quiz"]
        assert len(quiz) >= 1
        
        # Verify quiz structure
        for question in quiz:
            assert "question" in question
            assert "options" in question
            assert "correct" in question
            assert "explanation" in question
            assert len(question["options"]) == 4

    def test_get_resources(self):
        """Test fetching external learning resources."""
        response = client.get("/api/learning/content/resources")
        assert response.status_code == 200
        
        data = response.json()
        assert "primary_sources" in data
        assert "tools" in data
        assert "certifications" in data
        
        # Check primary sources include expected resources
        source_names = [s["name"] for s in data["primary_sources"]]
        assert "Zerodha Varsity" in source_names
        assert "StockCharts ChartSchool" in source_names
        assert "Investopedia Simulator" in source_names

    def test_invalid_module_returns_error(self):
        """Test that invalid module returns error."""
        response = client.get("/api/learning/content/modules/nonexistent")
        # API returns tuple with error dict, check if error in response
        data = response.json()
        # Check various error formats
        if isinstance(data, list):
            assert "error" in data[0] if data else True
        elif isinstance(data, dict):
            assert "error" in data or response.status_code >= 400
        else:
            assert response.status_code >= 400

    def test_quiz_submit(self):
        """Test quiz answer submission."""
        response = client.post(
            "/api/learning/content/quiz/submit",
            params={
                "module_id": "basics",
                "lesson_id": "b1-1",
                "question_index": 0,
                "answer": 1  # Correct answer
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "is_correct" in data
        assert "explanation" in data

    def test_quiz_correct_answer(self):
        """Test quiz returns correct when right answer given."""
        response = client.post(
            "/api/learning/content/quiz/submit",
            params={
                "module_id": "basics",
                "lesson_id": "b1-1",
                "question_index": 0,
                "answer": 1  # Partial ownership is correct
            }
        )
        data = response.json()
        assert data["is_correct"] == True

    def test_quiz_wrong_answer(self):
        """Test quiz returns incorrect when wrong answer given."""
        response = client.post(
            "/api/learning/content/quiz/submit",
            params={
                "module_id": "basics",
                "lesson_id": "b1-1",
                "question_index": 0,
                "answer": 0  # Wrong answer
            }
        )
        data = response.json()
        assert data["is_correct"] == False
        assert data["correct_answer"] == 1


class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_health_check(self):
        """Test service health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "service" in data

    def test_root_endpoint(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert "service" in data
        assert "version" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
