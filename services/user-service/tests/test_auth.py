"""
Comprehensive Test Suite for User Service
"""
import pytest
from unittest.mock import MagicMock, patch
from datetime import timedelta
from uuid import uuid4
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ============================================================================
# Test Security - Password Hashing (Mocked to avoid bcrypt Windows issues)
# ============================================================================

class TestPasswordHashing:
    def test_hash_password_creates_hash(self):
        """Test password hash creation with mock."""
        with patch("app.core.security.pwd_context") as mock_ctx:
            mock_ctx.hash.return_value = "$2b$12$mockedhash"
            from app.core.security import get_password_hash
            result = get_password_hash("test123")
            assert result == "$2b$12$mockedhash"

    def test_verify_password_correct(self):
        """Test password verification with mock."""
        with patch("app.core.security.pwd_context") as mock_ctx:
            mock_ctx.verify.return_value = True
            from app.core.security import verify_password
            result = verify_password("test", "hash")
            assert result is True

    def test_verify_password_incorrect(self):
        """Test password verification with wrong password."""
        with patch("app.core.security.pwd_context") as mock_ctx:
            mock_ctx.verify.return_value = False
            from app.core.security import verify_password
            result = verify_password("wrong", "hash")
            assert result is False


# ============================================================================
# Test Security - JWT Tokens  
# ============================================================================

class TestJWTTokens:
    def test_create_access_token(self):
        from app.core.security import create_access_token, decode_token
        user_id = str(uuid4())
        token = create_access_token(user_id)
        assert token is not None
        payload = decode_token(token)
        assert payload["sub"] == user_id
        assert payload["type"] == "access"

    def test_create_refresh_token(self):
        from app.core.security import create_refresh_token, decode_token
        user_id = str(uuid4())
        token = create_refresh_token(user_id)
        payload = decode_token(token)
        assert payload["sub"] == user_id
        assert payload["type"] == "refresh"

    def test_verify_valid_access_token(self):
        from app.core.security import create_access_token, verify_token
        user_id = str(uuid4())
        token = create_access_token(user_id)
        result = verify_token(token, "access")
        assert result == user_id

    def test_verify_wrong_token_type(self):
        from app.core.security import create_access_token, verify_token
        user_id = str(uuid4())
        token = create_access_token(user_id)
        result = verify_token(token, "refresh")
        assert result is None

    def test_verify_expired_token(self):
        from app.core.security import create_access_token, verify_token
        user_id = str(uuid4())
        token = create_access_token(user_id, expires_delta=timedelta(seconds=-1))
        result = verify_token(token, "access")
        assert result is None

    def test_verify_invalid_token(self):
        from app.core.security import verify_token
        result = verify_token("invalid.token.string", "access")
        assert result is None

    def test_token_with_additional_claims(self):
        from app.core.security import create_access_token, decode_token
        user_id = str(uuid4())
        claims = {"email": "test@example.com"}
        token = create_access_token(user_id, additional_claims=claims)
        payload = decode_token(token)
        assert payload["email"] == "test@example.com"


# ============================================================================
# Test User Schemas
# ============================================================================

class TestUserSchemas:
    def test_user_register_valid(self):
        from app.schemas.user import UserRegister
        user = UserRegister(
            email="test@example.com",
            password="SecurePa1",
            full_name="Test User"
        )
        assert user.email == "test@example.com"

    def test_user_register_invalid_email(self):
        from app.schemas.user import UserRegister
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            UserRegister(email="not-an-email", password="SecurePa1")

    def test_user_register_short_password(self):
        from app.schemas.user import UserRegister
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            UserRegister(email="test@example.com", password="sho")

    def test_user_register_missing_uppercase(self):
        from app.schemas.user import UserRegister
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            UserRegister(email="test@example.com", password="lowercase1")

    def test_user_register_missing_digit(self):
        from app.schemas.user import UserRegister
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            UserRegister(email="test@example.com", password="NoDigitHere")

    def test_user_login_valid(self):
        from app.schemas.user import UserLogin
        login = UserLogin(email="test@example.com", password="any")
        assert login.email == "test@example.com"

    def test_token_response_schema(self):
        from app.schemas.user import TokenResponse
        token = TokenResponse(
            access_token="abc123",
            refresh_token="def456",
            expires_in=1800
        )
        assert token.access_token == "abc123"
        assert token.token_type == "bearer"


# ============================================================================
# Test Settings
# ============================================================================

class TestSettings:
    def test_settings_load(self):
        from app.core.config import settings
        assert settings.APP_NAME == "user-service"
        assert settings.JWT_ALGORITHM == "HS256"
        assert settings.ACCESS_TOKEN_EXPIRE_MINUTES > 0

    def test_cors_origins_default(self):
        from app.core.config import settings
        assert len(settings.CORS_ORIGINS) > 0

    def test_database_url_async(self):
        from app.core.config import settings
        assert "asyncpg" in settings.database_url_async


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
