"""
API Dependencies
Common dependencies for API endpoints.
"""

from fastapi import Header, HTTPException


async def get_current_user_id(
    x_user_id: str = Header(..., alias="X-User-ID"),
) -> str:
    """
    Get the current user ID from request headers.
    
    In production, this would validate a JWT token.
    For paper trading, the user ID is passed directly.
    """
    if not x_user_id:
        raise HTTPException(
            status_code=401,
            detail="X-User-ID header is required",
        )
    return x_user_id
