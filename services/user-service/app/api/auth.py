"""
Authentication API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
import logging

from app.api.deps import get_user_service, get_current_user
from app.services.user_service import UserService
from app.models.user import User
from app.schemas.user import (
    UserRegister,
    UserLogin,
    GoogleAuthRequest,
    TokenResponse,
    RefreshTokenRequest,
    UserResponse,
    MessageResponse,
    ErrorResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        409: {"model": ErrorResponse, "description": "Email already exists"},
    },
)
async def register(
    data: UserRegister,
    service: UserService = Depends(get_user_service),
):
    """
    Register a new user with email and password.
    
    Returns access and refresh tokens upon successful registration.
    """
    # Check if email already exists
    existing_user = await service.get_user_by_email(data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    
    # Create user
    user = await service.create_user(data)
    
    # Generate tokens
    tokens = await service.create_tokens(user)
    
    logger.info(f"New user registered: {user.email}")
    return tokens


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid credentials"},
    },
)
async def login(
    data: UserLogin,
    service: UserService = Depends(get_user_service),
):
    """
    Login with email and password.
    
    Returns access and refresh tokens upon successful authentication.
    """
    user = await service.authenticate(data.email, data.password)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    tokens = await service.create_tokens(user)
    
    logger.info(f"User logged in: {user.email}")
    return tokens


@router.post(
    "/login/form",
    response_model=TokenResponse,
    include_in_schema=False,
)
async def login_form(
    form: OAuth2PasswordRequestForm = Depends(),
    service: UserService = Depends(get_user_service),
):
    """
    Login with OAuth2 password form (for Swagger UI).
    """
    user = await service.authenticate(form.username, form.password)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    tokens = await service.create_tokens(user)
    return tokens


@router.post(
    "/google",
    response_model=TokenResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid Google token"},
    },
)
async def google_auth(
    data: GoogleAuthRequest,
    service: UserService = Depends(get_user_service),
):
    """
    Authenticate with Google OAuth.
    
    Accepts a Google ID token and returns access and refresh tokens.
    Creates a new user if one doesn't exist.
    """
    try:
        from google.oauth2 import id_token
        from google.auth.transport import requests
        from app.core.config import settings
        
        # Verify Google token
        idinfo = id_token.verify_oauth2_token(
            data.token,
            requests.Request(),
            settings.GOOGLE_CLIENT_ID,
        )
        
        google_id = idinfo["sub"]
        email = idinfo["email"]
        full_name = idinfo.get("name")
        avatar_url = idinfo.get("picture")
        
    except ValueError as e:
        logger.warning(f"Invalid Google token: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google token",
        )
    except Exception as e:
        logger.error(f"Google auth error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Failed to verify Google token",
        )
    
    # Check for existing user
    user = await service.get_user_by_google_id(google_id)
    
    if user is None:
        # Check if email is already registered
        user = await service.get_user_by_email(email)
        
        if user:
            # Link Google account to existing user
            user.google_id = google_id
            if not user.avatar_url and avatar_url:
                user.avatar_url = avatar_url
        else:
            # Create new user
            user = await service.create_oauth_user(
                email=email,
                google_id=google_id,
                full_name=full_name,
                avatar_url=avatar_url,
            )
    
    tokens = await service.create_tokens(user)
    
    logger.info(f"User logged in via Google: {user.email}")
    return tokens


@router.post(
    "/refresh",
    response_model=TokenResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid refresh token"},
    },
)
async def refresh_token(
    data: RefreshTokenRequest,
    service: UserService = Depends(get_user_service),
):
    """
    Refresh access token using refresh token.
    
    Returns new access and refresh tokens.
    """
    tokens = await service.refresh_tokens(data.refresh_token)
    
    if tokens is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return tokens


@router.post(
    "/logout",
    response_model=MessageResponse,
)
async def logout(
    data: RefreshTokenRequest,
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    """
    Logout user by revoking refresh token.
    """
    await service.revoke_refresh_token(data.refresh_token)
    
    logger.info(f"User logged out: {current_user.email}")
    return MessageResponse(message="Successfully logged out")


@router.post(
    "/logout/all",
    response_model=MessageResponse,
)
async def logout_all(
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    """
    Logout user from all devices by revoking all refresh tokens.
    """
    count = await service.revoke_all_tokens(current_user.id)
    
    logger.info(f"User logged out from all devices: {current_user.email} ({count} tokens)")
    return MessageResponse(message=f"Logged out from {count} device(s)")


@router.get(
    "/me",
    response_model=UserResponse,
)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    """
    Get current authenticated user profile.
    """
    return current_user
