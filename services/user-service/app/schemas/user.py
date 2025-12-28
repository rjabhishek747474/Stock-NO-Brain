"""
Pydantic schemas for User Service.
"""

from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, field_validator
import re


# ==========================================
# Authentication Schemas
# ==========================================

class UserRegister(BaseModel):
    """Schema for user registration."""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    full_name: Optional[str] = Field(None, max_length=255)
    
    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength."""
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        return v


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class GoogleAuthRequest(BaseModel):
    """Schema for Google OAuth authentication."""
    token: str = Field(..., description="Google OAuth ID token")


class TokenResponse(BaseModel):
    """Schema for token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = Field(..., description="Access token expiration in seconds")


class RefreshTokenRequest(BaseModel):
    """Schema for token refresh request."""
    refresh_token: str


# ==========================================
# User Profile Schemas
# ==========================================

class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None


class UserResponse(BaseModel):
    """Schema for user response."""
    id: UUID
    email: EmailStr
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None
    is_onboarded: bool
    persona: Optional[str] = None
    risk_score: Optional[int] = None
    goals: List[str] = []
    is_active: bool
    is_verified: bool
    is_premium: bool
    created_at: datetime
    last_login_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """Schema for updating user profile."""
    full_name: Optional[str] = Field(None, max_length=255)
    avatar_url: Optional[str] = Field(None, max_length=500)
    phone: Optional[str] = Field(None, max_length=20)


# ==========================================
# Onboarding Schemas
# ==========================================

class OnboardingRequest(BaseModel):
    """Schema for completing onboarding."""
    persona: str = Field(..., description="User persona type")
    risk_score: int = Field(..., ge=1, le=10, description="Risk tolerance 1-10")
    risk_answers: Optional[dict] = Field(default_factory=dict)
    goals: List[str] = Field(..., min_length=1, description="Investment goals")
    investment_horizon: Optional[str] = Field(
        None, 
        pattern="^(short|medium|long)$",
        description="Investment time horizon"
    )
    initial_capital: Optional[str] = None
    
    @field_validator("persona")
    @classmethod
    def validate_persona(cls, v: str) -> str:
        valid_personas = ["beginner", "retail", "serious", "mentor"]
        if v.lower() not in valid_personas:
            raise ValueError(f"Persona must be one of: {valid_personas}")
        return v.lower()
    
    @field_validator("goals")
    @classmethod
    def validate_goals(cls, v: List[str]) -> List[str]:
        valid_goals = ["growth", "income", "preservation", "speculation"]
        for goal in v:
            if goal.lower() not in valid_goals:
                raise ValueError(f"Invalid goal: {goal}. Must be one of: {valid_goals}")
        return [g.lower() for g in v]


class OnboardingResponse(BaseModel):
    """Schema for onboarding response."""
    success: bool = True
    message: str = "Onboarding completed successfully"
    user: UserResponse


# ==========================================
# Preferences Schemas
# ==========================================

class NotificationPreferences(BaseModel):
    """Notification preferences."""
    email: bool = True
    push: bool = True
    sms: bool = False


class UserPreferences(BaseModel):
    """User preferences schema."""
    theme: str = Field("light", pattern="^(light|dark|system)$")
    language: str = Field("en", max_length=5)
    timezone: str = Field("UTC", max_length=50)
    notifications: NotificationPreferences = Field(default_factory=NotificationPreferences)
    
    class Config:
        from_attributes = True


class PreferencesResponse(BaseModel):
    """Preferences response."""
    preferences: UserPreferences


# ==========================================
# General Responses
# ==========================================

class MessageResponse(BaseModel):
    """Generic message response."""
    success: bool = True
    message: str


class ErrorResponse(BaseModel):
    """Error response schema."""
    error: dict = Field(
        ...,
        example={
            "code": "ERROR_CODE",
            "message": "Error description",
            "details": {}
        }
    )
