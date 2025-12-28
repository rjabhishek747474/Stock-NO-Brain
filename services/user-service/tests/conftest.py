"""
Test configuration and fixtures for User Service.
"""
import pytest
import asyncio
from typing import Generator
from unittest.mock import AsyncMock, MagicMock


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create event loop for async tests."""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_db():
    """Mock database session."""
    db = AsyncMock()
    db.execute = AsyncMock()
    db.commit = AsyncMock()
    db.refresh = AsyncMock()
    db.close = AsyncMock()
    return db


@pytest.fixture
def mock_user():
    """Mock user object."""
    from uuid import uuid4
    from datetime import datetime
    
    user = MagicMock()
    user.id = uuid4()
    user.email = "test@example.com"
    user.full_name = "Test User"
    user.hashed_password = "$2b$12$test_hash"
    user.is_active = True
    user.is_onboarded = False
    user.persona = None
    user.avatar_url = None
    user.preferences = {}
    user.created_at = datetime.utcnow()
    user.updated_at = datetime.utcnow()
    return user


@pytest.fixture
def mock_user_service(mock_user):
    """Mock user service."""
    from app.services.user_service import UserService
    
    service = AsyncMock(spec=UserService)
    service.get_user_by_email.return_value = None
    service.get_user_by_id.return_value = mock_user
    service.create_user.return_value = mock_user
    service.authenticate.return_value = mock_user
    service.create_tokens.return_value = {
        "access_token": "mock_access_token",
        "refresh_token": "mock_refresh_token",
        "token_type": "bearer",
        "user": {
            "id": str(mock_user.id),
            "email": mock_user.email,
            "full_name": mock_user.full_name,
            "is_onboarded": mock_user.is_onboarded,
        }
    }
    return service
