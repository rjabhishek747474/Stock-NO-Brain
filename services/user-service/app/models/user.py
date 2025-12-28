"""
User database models.
"""

import enum
from datetime import datetime
from typing import Optional, List
from uuid import uuid4

from sqlalchemy import (
    Column,
    String,
    Boolean,
    DateTime,
    Integer,
    Enum as SQLEnum,
    JSON,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class PersonaType(str, enum.Enum):
    """User persona types based on experience level."""
    BEGINNER = "beginner"
    RETAIL = "retail"
    SERIOUS = "serious"
    MENTOR = "mentor"


class GoalType(str, enum.Enum):
    """Investment goal types."""
    GROWTH = "growth"
    INCOME = "income"
    PRESERVATION = "preservation"
    SPECULATION = "speculation"


class User(Base):
    """User model for authentication and profile management."""
    
    __tablename__ = "users"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    
    # Authentication
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=True)  # Null for OAuth users
    
    # OAuth
    google_id = Column(String(255), unique=True, nullable=True, index=True)
    
    # Profile
    full_name = Column(String(255), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    phone = Column(String(20), nullable=True)
    
    # Onboarding
    is_onboarded = Column(Boolean, default=False, nullable=False)
    persona = Column(SQLEnum(PersonaType), nullable=True)
    
    # Risk Profile (1-10 scale)
    risk_score = Column(Integer, nullable=True)
    risk_answers = Column(JSON, default=dict)  # Store quiz answers
    
    # Investment Goals
    goals = Column(JSON, default=list)  # List of GoalType values
    investment_horizon = Column(String(50), nullable=True)  # short, medium, long
    initial_capital = Column(String(50), nullable=True)  # Range like "1000-5000"
    
    # Preferences
    preferences = Column(JSON, default=dict)
    # Example preferences:
    # {
    #     "theme": "dark",
    #     "notifications": {"email": true, "push": true},
    #     "language": "en",
    #     "timezone": "UTC"
    # }
    
    # Account status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_premium = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    last_login_at = Column(DateTime, nullable=True)
    
    # Verification
    email_verified_at = Column(DateTime, nullable=True)
    
    def __repr__(self) -> str:
        return f"<User {self.email}>"
    
    @property
    def is_oauth_user(self) -> bool:
        """Check if user registered via OAuth."""
        return self.google_id is not None
    
    @property
    def display_name(self) -> str:
        """Get display name for user."""
        return self.full_name or self.email.split("@")[0]


class RefreshToken(Base):
    """Refresh token storage for token management."""
    
    __tablename__ = "refresh_tokens"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    token = Column(Text, nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    revoked_at = Column(DateTime, nullable=True)
    
    @property
    def is_valid(self) -> bool:
        """Check if token is still valid."""
        return (
            self.revoked_at is None and
            self.expires_at > datetime.utcnow()
        )
