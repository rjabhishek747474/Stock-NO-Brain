"""
User management API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
import logging

from app.api.deps import (
    get_user_service,
    get_current_user,
    get_onboarded_user,
)
from app.services.user_service import UserService
from app.models.user import User
from app.schemas.user import (
    UserResponse,
    UserUpdate,
    OnboardingRequest,
    OnboardingResponse,
    UserPreferences,
    PreferencesResponse,
    MessageResponse,
    ErrorResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get(
    "/me",
    response_model=UserResponse,
)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
):
    """
    Get current user profile.
    """
    return current_user


@router.put(
    "/me",
    response_model=UserResponse,
)
async def update_current_user(
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    """
    Update current user profile.
    """
    user = await service.update_user(current_user.id, data)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    logger.info(f"User profile updated: {user.email}")
    return user


@router.post(
    "/onboarding",
    response_model=OnboardingResponse,
)
async def complete_onboarding(
    data: OnboardingRequest,
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    """
    Complete user onboarding.
    
    Sets persona, risk profile, and investment goals.
    """
    if current_user.is_onboarded:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Onboarding already completed",
        )
    
    user = await service.complete_onboarding(current_user.id, data)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    logger.info(f"User completed onboarding: {user.email}")
    return OnboardingResponse(user=UserResponse.model_validate(user))


@router.get(
    "/me/preferences",
    response_model=PreferencesResponse,
)
async def get_preferences(
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    """
    Get current user preferences.
    """
    prefs = await service.get_preferences(current_user.id)
    
    # Return default preferences if none set
    if not prefs:
        prefs = UserPreferences().model_dump()
    
    return PreferencesResponse(preferences=UserPreferences(**prefs))


@router.put(
    "/me/preferences",
    response_model=PreferencesResponse,
)
async def update_preferences(
    data: UserPreferences,
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    """
    Update current user preferences.
    """
    user = await service.update_preferences(current_user.id, data)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    logger.info(f"User preferences updated: {user.email}")
    return PreferencesResponse(preferences=data)


@router.get(
    "/me/onboarding-status",
    response_model=dict,
)
async def get_onboarding_status(
    current_user: User = Depends(get_current_user),
):
    """
    Get user onboarding status and progress.
    """
    return {
        "is_onboarded": current_user.is_onboarded,
        "persona": current_user.persona.value if current_user.persona else None,
        "risk_score": current_user.risk_score,
        "goals": current_user.goals,
        "investment_horizon": current_user.investment_horizon,
        "steps_completed": {
            "profile": bool(current_user.full_name),
            "persona": current_user.persona is not None,
            "risk_profile": current_user.risk_score is not None,
            "goals": len(current_user.goals) > 0 if current_user.goals else False,
        }
    }


@router.delete(
    "/me",
    response_model=MessageResponse,
)
async def delete_current_user(
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    """
    Soft delete current user account.
    
    Deactivates the account rather than permanently deleting.
    """
    current_user.is_active = False
    await service.db.flush()
    
    # Revoke all tokens
    await service.revoke_all_tokens(current_user.id)
    
    logger.info(f"User account deactivated: {current_user.email}")
    return MessageResponse(message="Account successfully deactivated")
