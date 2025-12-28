"""
API Key Management for Automated Strategies
Sandbox environment for algo trading bots.
"""

from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID, uuid4
from datetime import datetime, timedelta
import secrets
import hashlib

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user_id
from app.models.api_keys import APIKey

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


class CreateAPIKeyRequest(BaseModel):
    name: str
    permissions: List[str] = ["read", "trade"]  # read, trade, account
    rate_limit: int = 60  # requests per minute
    expires_in_days: Optional[int] = 90


class APIKeyResponse(BaseModel):
    id: str
    name: str
    key_prefix: str  # First 8 chars of key (for identification)
    permissions: List[str]
    rate_limit: int
    created_at: str
    expires_at: Optional[str]
    last_used_at: Optional[str]
    is_active: bool


@router.post("", response_model=dict)
async def create_api_key(
    data: CreateAPIKeyRequest,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new API key for automated trading.
    
    IMPORTANT: The full API key is only shown once. Store it securely.
    """
    # Generate secure API key
    api_key = f"sk_paper_{secrets.token_urlsafe(32)}"
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()
    
    # Calculate expiry
    expires_at = None
    if data.expires_in_days:
        expires_at = datetime.utcnow() + timedelta(days=data.expires_in_days)
    
    # Create key record
    key_record = APIKey(
        user_id=UUID(user_id),
        name=data.name,
        key_hash=key_hash,
        key_prefix=api_key[:15],  # Store prefix for identification
        permissions=",".join(data.permissions),
        rate_limit=data.rate_limit,
        expires_at=expires_at,
    )
    
    db.add(key_record)
    await db.commit()
    await db.refresh(key_record)
    
    return {
        "id": str(key_record.id),
        "name": key_record.name,
        "api_key": api_key,  # Only shown once!
        "key_prefix": key_record.key_prefix,
        "permissions": data.permissions,
        "rate_limit": data.rate_limit,
        "expires_at": expires_at.isoformat() if expires_at else None,
        "warning": "This is the only time your API key will be shown. Store it securely!",
    }


@router.get("")
async def list_api_keys(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """List all API keys for the current user."""
    query = select(APIKey).where(APIKey.user_id == UUID(user_id))
    result = await db.execute(query)
    keys = result.scalars().all()
    
    return {
        "keys": [
            {
                "id": str(key.id),
                "name": key.name,
                "key_prefix": key.key_prefix,
                "permissions": key.permissions.split(",") if key.permissions else [],
                "rate_limit": key.rate_limit,
                "created_at": key.created_at.isoformat(),
                "expires_at": key.expires_at.isoformat() if key.expires_at else None,
                "last_used_at": key.last_used_at.isoformat() if key.last_used_at else None,
                "is_active": key.is_active,
                "request_count": key.request_count,
            }
            for key in keys
        ]
    }


@router.delete("/{key_id}")
async def revoke_api_key(
    key_id: UUID,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Revoke an API key."""
    query = select(APIKey).where(
        APIKey.id == key_id,
        APIKey.user_id == UUID(user_id),
    )
    result = await db.execute(query)
    key = result.scalar_one_or_none()
    
    if not key:
        raise HTTPException(status_code=404, detail="API key not found")
    
    key.is_active = False
    await db.commit()
    
    return {"success": True, "message": "API key revoked"}


@router.get("/{key_id}/usage")
async def get_api_key_usage(
    key_id: UUID,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Get usage statistics for an API key."""
    query = select(APIKey).where(
        APIKey.id == key_id,
        APIKey.user_id == UUID(user_id),
    )
    result = await db.execute(query)
    key = result.scalar_one_or_none()
    
    if not key:
        raise HTTPException(status_code=404, detail="API key not found")
    
    return {
        "key_id": str(key.id),
        "name": key.name,
        "total_requests": key.request_count,
        "last_used_at": key.last_used_at.isoformat() if key.last_used_at else None,
        "rate_limit": key.rate_limit,
        "is_active": key.is_active,
    }


# Dependency for API key authentication
async def verify_api_key(
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Verify an API key and return user info.
    Use this as a dependency for bot-accessible endpoints.
    """
    key_hash = hashlib.sha256(x_api_key.encode()).hexdigest()
    
    query = select(APIKey).where(
        APIKey.key_hash == key_hash,
        APIKey.is_active == True,
    )
    result = await db.execute(query)
    key = result.scalar_one_or_none()
    
    if not key:
        raise HTTPException(
            status_code=401,
            detail="Invalid or revoked API key",
        )
    
    # Check expiry
    if key.expires_at and key.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=401,
            detail="API key has expired",
        )
    
    # Update usage stats
    key.request_count += 1
    key.last_used_at = datetime.utcnow()
    await db.commit()
    
    return {
        "user_id": str(key.user_id),
        "permissions": key.permissions.split(",") if key.permissions else [],
        "rate_limit": key.rate_limit,
    }
