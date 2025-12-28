"""
Journal models: Entries and Tags
"""

from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base


class JournalEntry(Base):
    """Trading journal entry."""
    __tablename__ = "journal_entries"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    
    # Link to a specific trade (optional)
    trade_id = Column(UUID(as_uuid=True), ForeignKey("paper_trades.id"), nullable=True)
    
    # Symbol for easy filtering
    symbol = Column(String(20), nullable=True, index=True)
    
    # Entry type for categorization
    entry_type = Column(String(50), default="general")
    # Options: general, trade_idea, trade_review, lesson, mistake
    
    # Emotional state tracking
    mood = Column(String(50), nullable=True)
    # Options: confident, nervous, greedy, fearful, neutral
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class JournalTag(Base):
    """Tags for journal entries."""
    __tablename__ = "journal_tags"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    entry_id = Column(UUID(as_uuid=True), ForeignKey("journal_entries.id"), nullable=False, index=True)
    tag = Column(String(50), nullable=False, index=True)
