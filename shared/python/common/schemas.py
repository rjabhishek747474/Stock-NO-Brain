"""
Shared Pydantic schemas used across microservices.
"""

from datetime import datetime
from typing import Optional, Generic, TypeVar, List
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr


# Generic type for paginated responses
T = TypeVar("T")


# ==========================================
# Base Schemas
# ==========================================

class BaseSchema(BaseModel):
    """Base schema with common configuration."""
    
    class Config:
        from_attributes = True
        populate_by_name = True


class TimestampMixin(BaseModel):
    """Mixin for created/updated timestamps."""
    created_at: datetime
    updated_at: datetime


# ==========================================
# Response Schemas
# ==========================================

class SuccessResponse(BaseModel):
    """Generic success response."""
    success: bool = True
    message: str = "Operation completed successfully"


class ErrorResponse(BaseModel):
    """Generic error response."""
    error: dict = Field(
        ...,
        example={
            "code": "ERROR_CODE",
            "message": "Error description",
            "details": {}
        }
    )


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response."""
    items: List[T]
    total: int
    page: int
    page_size: int
    pages: int
    
    @classmethod
    def create(
        cls,
        items: List[T],
        total: int,
        page: int,
        page_size: int,
    ) -> "PaginatedResponse[T]":
        """Create paginated response from items and pagination info."""
        pages = (total + page_size - 1) // page_size
        return cls(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )


class PaginationParams(BaseModel):
    """Pagination parameters."""
    page: int = Field(1, ge=1, description="Page number")
    page_size: int = Field(20, ge=1, le=100, description="Items per page")
    
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


# ==========================================
# User Schemas (shared across services)
# ==========================================

class UserBase(BaseModel):
    """Base user information shared across services."""
    id: UUID
    email: EmailStr
    full_name: Optional[str] = None
    is_active: bool = True


class UserContext(BaseModel):
    """User context extracted from JWT token."""
    user_id: str
    email: Optional[str] = None
    roles: List[str] = []


# ==========================================
# Stock Schemas (shared across services)
# ==========================================

class StockBase(BaseModel):
    """Base stock information."""
    symbol: str
    name: str
    sector: Optional[str] = None
    industry: Optional[str] = None
    exchange: Optional[str] = None


class StockPrice(BaseModel):
    """Stock price data point."""
    symbol: str
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    adjusted_close: Optional[float] = None


class StockQuote(BaseModel):
    """Real-time stock quote."""
    symbol: str
    price: float
    change: float
    change_percent: float
    volume: int
    timestamp: datetime


# ==========================================
# Order Schemas (shared across services)
# ==========================================

class OrderType(str):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"


class OrderSide(str):
    BUY = "buy"
    SELL = "sell"


class OrderStatus(str):
    PENDING = "pending"
    OPEN = "open"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class OrderBase(BaseModel):
    """Base order information."""
    symbol: str
    side: str  # buy or sell
    order_type: str  # market, limit, etc.
    quantity: float
    price: Optional[float] = None  # Required for limit orders


# ==========================================
# Event Schemas (for pub/sub)
# ==========================================

class EventBase(BaseModel):
    """Base event schema for pub/sub."""
    event_type: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    source_service: str
    correlation_id: Optional[str] = None


class UserCreatedEvent(EventBase):
    """Event published when a user is created."""
    event_type: str = "user.created"
    user_id: str
    email: str


class LessonCompletedEvent(EventBase):
    """Event published when a lesson is completed."""
    event_type: str = "lesson.completed"
    user_id: str
    lesson_id: str
    course_id: str


class OrderExecutedEvent(EventBase):
    """Event published when an order is executed."""
    event_type: str = "order.executed"
    user_id: str
    order_id: str
    symbol: str
    side: str
    quantity: float
    price: float
