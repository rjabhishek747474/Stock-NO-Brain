"""
Schemas module initialization.
"""

from app.schemas.user import (
    UserRegister,
    UserLogin,
    GoogleAuthRequest,
    TokenResponse,
    RefreshTokenRequest,
    UserBase,
    UserResponse,
    UserUpdate,
    OnboardingRequest,
    OnboardingResponse,
    UserPreferences,
    PreferencesResponse,
    MessageResponse,
    ErrorResponse,
)

__all__ = [
    "UserRegister",
    "UserLogin",
    "GoogleAuthRequest",
    "TokenResponse",
    "RefreshTokenRequest",
    "UserBase",
    "UserResponse",
    "UserUpdate",
    "OnboardingRequest",
    "OnboardingResponse",
    "UserPreferences",
    "PreferencesResponse",
    "MessageResponse",
    "ErrorResponse",
]
