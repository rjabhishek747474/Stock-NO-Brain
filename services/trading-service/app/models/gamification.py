"""
Gamification models: Progress, Badges, Achievements.
"""

from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base


class UserProgress(Base):
    """User's XP and level progress."""
    __tablename__ = "user_progress"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, unique=True, index=True)
    
    xp = Column(Integer, default=0)
    current_streak = Column(Integer, default=0)  # Consecutive winning trades
    best_streak = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class UserBadge(Base):
    """Badges earned by users."""
    __tablename__ = "user_badges"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    badge_id = Column(String(50), nullable=False)
    
    earned_at = Column(DateTime, default=datetime.utcnow)


class UserAchievement(Base):
    """Track achievement progress."""
    __tablename__ = "user_achievements"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    achievement_id = Column(String(50), nullable=False)
    
    current_progress = Column(Integer, default=0)
    target_progress = Column(Integer, default=1)
    
    completed = Column(Integer, default=0)  # 0 or 1
    completed_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
