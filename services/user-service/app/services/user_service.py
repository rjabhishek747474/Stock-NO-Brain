"""
User service business logic.
"""

from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID
import logging

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, RefreshToken, PersonaType
from app.schemas.user import (
    UserRegister,
    UserUpdate,
    OnboardingRequest,
    UserPreferences,
)
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
)
from app.core.config import settings
from app.core.events import publish_user_created, publish_user_onboarded

logger = logging.getLogger(__name__)


class UserService:
    """Service class for user operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_user_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by ID."""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        result = await self.db.execute(
            select(User).where(User.email == email.lower())
        )
        return result.scalar_one_or_none()
    
    async def get_user_by_google_id(self, google_id: str) -> Optional[User]:
        """Get user by Google ID."""
        result = await self.db.execute(
            select(User).where(User.google_id == google_id)
        )
        return result.scalar_one_or_none()
    
    async def create_user(self, data: UserRegister) -> User:
        """Create a new user with email/password."""
        user = User(
            email=data.email.lower(),
            hashed_password=get_password_hash(data.password),
            full_name=data.full_name,
            is_active=True,
            is_verified=False,
        )
        
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        
        # Publish event
        await publish_user_created(str(user.id), user.email)
        
        logger.info(f"Created user: {user.email}")
        return user
    
    async def create_oauth_user(
        self,
        email: str,
        google_id: str,
        full_name: Optional[str] = None,
        avatar_url: Optional[str] = None,
    ) -> User:
        """Create a new user via OAuth."""
        user = User(
            email=email.lower(),
            google_id=google_id,
            full_name=full_name,
            avatar_url=avatar_url,
            is_active=True,
            is_verified=True,  # OAuth users are pre-verified
        )
        
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        
        # Publish event
        await publish_user_created(str(user.id), user.email)
        
        logger.info(f"Created OAuth user: {user.email}")
        return user
    
    async def authenticate(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email/password."""
        user = await self.get_user_by_email(email)
        
        if user is None:
            return None
        
        if user.hashed_password is None:
            # OAuth-only user
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        if not user.is_active:
            return None
        
        # Update last login
        user.last_login_at = datetime.utcnow()
        await self.db.flush()
        
        return user
    
    async def update_user(self, user_id: UUID, data: UserUpdate) -> Optional[User]:
        """Update user profile."""
        user = await self.get_user_by_id(user_id)
        
        if user is None:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(user, field, value)
        
        user.updated_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(user)
        
        logger.info(f"Updated user: {user.email}")
        return user
    
    async def complete_onboarding(
        self,
        user_id: UUID,
        data: OnboardingRequest,
    ) -> Optional[User]:
        """Complete user onboarding."""
        user = await self.get_user_by_id(user_id)
        
        if user is None:
            return None
        
        user.is_onboarded = True
        user.persona = PersonaType(data.persona)
        user.risk_score = data.risk_score
        user.risk_answers = data.risk_answers
        user.goals = data.goals
        user.investment_horizon = data.investment_horizon
        user.initial_capital = data.initial_capital
        user.updated_at = datetime.utcnow()
        
        await self.db.flush()
        await self.db.refresh(user)
        
        # Publish event
        await publish_user_onboarded(str(user.id), data.persona)
        
        logger.info(f"Completed onboarding for user: {user.email}")
        return user
    
    async def update_preferences(
        self,
        user_id: UUID,
        preferences: UserPreferences,
    ) -> Optional[User]:
        """Update user preferences."""
        user = await self.get_user_by_id(user_id)
        
        if user is None:
            return None
        
        user.preferences = preferences.model_dump()
        user.updated_at = datetime.utcnow()
        
        await self.db.flush()
        await self.db.refresh(user)
        
        return user
    
    async def get_preferences(self, user_id: UUID) -> Optional[dict]:
        """Get user preferences."""
        user = await self.get_user_by_id(user_id)
        
        if user is None:
            return None
        
        return user.preferences or {}
    
    async def create_tokens(self, user: User) -> dict:
        """Create access and refresh tokens for user."""
        access_token = create_access_token(
            subject=str(user.id),
            additional_claims={"email": user.email},
        )
        
        refresh_token = create_refresh_token(subject=str(user.id))
        
        # Store refresh token
        token_record = RefreshToken(
            user_id=user.id,
            token=refresh_token,
            expires_at=datetime.utcnow() + timedelta(
                days=settings.REFRESH_TOKEN_EXPIRE_DAYS
            ),
        )
        self.db.add(token_record)
        await self.db.flush()
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }
    
    async def refresh_tokens(self, refresh_token: str) -> Optional[dict]:
        """Refresh access token using refresh token."""
        from app.core.security import verify_token
        
        # Verify token
        user_id = verify_token(refresh_token, token_type="refresh")
        if user_id is None:
            return None
        
        # Check if token is in database and not revoked
        result = await self.db.execute(
            select(RefreshToken).where(
                RefreshToken.token == refresh_token,
                RefreshToken.revoked_at.is_(None),
            )
        )
        token_record = result.scalar_one_or_none()
        
        if token_record is None or not token_record.is_valid:
            return None
        
        # Get user
        user = await self.get_user_by_id(UUID(user_id))
        if user is None or not user.is_active:
            return None
        
        # Revoke old token
        token_record.revoked_at = datetime.utcnow()
        
        # Create new tokens
        return await self.create_tokens(user)
    
    async def revoke_refresh_token(self, refresh_token: str) -> bool:
        """Revoke a refresh token (logout)."""
        result = await self.db.execute(
            select(RefreshToken).where(RefreshToken.token == refresh_token)
        )
        token_record = result.scalar_one_or_none()
        
        if token_record is None:
            return False
        
        token_record.revoked_at = datetime.utcnow()
        await self.db.flush()
        
        return True
    
    async def revoke_all_tokens(self, user_id: UUID) -> int:
        """Revoke all refresh tokens for a user."""
        result = await self.db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=datetime.utcnow())
        )
        
        return result.rowcount
