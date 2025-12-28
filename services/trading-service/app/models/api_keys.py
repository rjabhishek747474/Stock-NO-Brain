"""
API Key model for automated strategy access.
"""

from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Text
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base


class APIKey(Base):
    """API Key for automated trading bots."""
    __tablename__ = "api_keys"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    
    name = Column(String(100), nullable=False)
    key_hash = Column(String(64), nullable=False, unique=True)  # SHA256 hash
    key_prefix = Column(String(20), nullable=False)  # For identification
    
    permissions = Column(String(100))  # Comma-separated: read,trade,account
    rate_limit = Column(Integer, default=60)  # Requests per minute
    
    is_active = Column(Boolean, default=True)
    request_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)
    last_used_at = Column(DateTime, nullable=True)
