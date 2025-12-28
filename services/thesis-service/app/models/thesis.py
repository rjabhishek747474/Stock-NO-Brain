"""
Thesis models: Investment thesis blocks
"""

import enum
from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, JSON, Enum as SQLEnum, Float
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base


class ThesisStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"


class InvestmentThesis(Base):
    """One-page investment thesis."""
    __tablename__ = "investment_theses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    
    # Core thesis
    title = Column(String(255))
    summary = Column(Text)  # Main investment thesis summary
    
    # Structured blocks (JSON for flexibility)
    company_overview = Column(JSON)  # What the company does
    investment_rationale = Column(JSON)  # Why invest - bull case
    key_risks = Column(JSON)  # Bear case / risks
    valuation_assessment = Column(JSON)  # Is it cheap/expensive?
    catalysts = Column(JSON)  # Upcoming events/triggers
    
    # Trade plan integration
    entry_price = Column(Float)
    target_price = Column(Float)
    stop_loss_price = Column(Float)
    time_horizon = Column(String(50))  # short, medium, long
    position_size_percent = Column(Float)  # % of portfolio
    
    # Evidence links
    evidence = Column(JSON)  # Links to sources, research
    
    # Score from research service
    research_score = Column(Float)
    score_breakdown = Column(JSON)
    
    status = Column(SQLEnum(ThesisStatus), default=ThesisStatus.DRAFT)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ThesisBlock(Base):
    """Individual editable block within a thesis."""
    __tablename__ = "thesis_blocks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    thesis_id = Column(UUID(as_uuid=True), ForeignKey("investment_theses.id"), nullable=False)
    
    block_type = Column(String(50), nullable=False)  # overview, rationale, risk, etc.
    order = Column(Float, default=0)  # For ordering blocks
    
    title = Column(String(255))
    content = Column(Text)
    data = Column(JSON)  # Structured data if needed
    
    is_auto_generated = Column(String(10), default="false")  # Was this auto-filled?
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
