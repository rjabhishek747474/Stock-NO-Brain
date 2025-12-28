"""
Push Notifications API
Alert notifications for price triggers, order fills, and achievements.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID, uuid4
from datetime import datetime
from enum import Enum

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user_id
from app.models.notifications import PushSubscription, Notification

router = APIRouter(prefix="/notifications", tags=["notifications"])


class NotificationType(str, Enum):
    PRICE_ALERT = "price_alert"
    ORDER_FILLED = "order_filled"
    STOP_TRIGGERED = "stop_triggered"
    BADGE_EARNED = "badge_earned"
    LEVEL_UP = "level_up"
    DAILY_SUMMARY = "daily_summary"
    NEWS = "news"


class SubscribeRequest(BaseModel):
    device_token: str
    platform: str = "web"  # web, ios, android
    topics: List[str] = ["all"]  # price_alerts, orders, achievements, news


class NotificationPreferences(BaseModel):
    price_alerts: bool = True
    order_updates: bool = True
    achievements: bool = True
    news: bool = False
    daily_summary: bool = True
    marketing: bool = False


@router.post("/subscribe")
async def subscribe_push(
    data: SubscribeRequest,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Subscribe a device for push notifications.
    
    For web push, use the browser's Push API to get the subscription.
    """
    # Check if already subscribed
    query = select(PushSubscription).where(
        PushSubscription.user_id == UUID(user_id),
        PushSubscription.device_token == data.device_token,
    )
    result = await db.execute(query)
    existing = result.scalar_one_or_none()
    
    if existing:
        # Update existing subscription
        existing.topics = ",".join(data.topics)
        existing.updated_at = datetime.utcnow()
    else:
        # Create new subscription
        subscription = PushSubscription(
            user_id=UUID(user_id),
            device_token=data.device_token,
            platform=data.platform,
            topics=",".join(data.topics),
        )
        db.add(subscription)
    
    await db.commit()
    
    return {
        "success": True,
        "message": "Subscribed to push notifications",
        "topics": data.topics,
    }


@router.delete("/unsubscribe")
async def unsubscribe_push(
    device_token: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Unsubscribe a device from push notifications."""
    query = select(PushSubscription).where(
        PushSubscription.user_id == UUID(user_id),
        PushSubscription.device_token == device_token,
    )
    result = await db.execute(query)
    subscription = result.scalar_one_or_none()
    
    if subscription:
        await db.delete(subscription)
        await db.commit()
    
    return {"success": True, "message": "Unsubscribed from push notifications"}


@router.get("/preferences")
async def get_preferences(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Get notification preferences."""
    # Get all subscriptions for user
    query = select(PushSubscription).where(PushSubscription.user_id == UUID(user_id))
    result = await db.execute(query)
    subscriptions = result.scalars().all()
    
    # Aggregate topics
    all_topics = set()
    for sub in subscriptions:
        if sub.topics:
            all_topics.update(sub.topics.split(","))
    
    return {
        "subscribed_devices": len(subscriptions),
        "topics": list(all_topics),
        "preferences": {
            "price_alerts": "price_alerts" in all_topics or "all" in all_topics,
            "order_updates": "orders" in all_topics or "all" in all_topics,
            "achievements": "achievements" in all_topics or "all" in all_topics,
            "news": "news" in all_topics,
        },
    }


@router.get("")
async def list_notifications(
    unread_only: bool = False,
    limit: int = 50,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """List user's notifications."""
    query = select(Notification).where(
        Notification.user_id == UUID(user_id)
    ).order_by(desc(Notification.created_at)).limit(limit)
    
    if unread_only:
        query = query.where(Notification.read == False)
    
    result = await db.execute(query)
    notifications = result.scalars().all()
    
    return {
        "count": len(notifications),
        "notifications": [
            {
                "id": str(n.id),
                "type": n.notification_type,
                "title": n.title,
                "message": n.message,
                "data": n.data,
                "read": n.read,
                "created_at": n.created_at.isoformat(),
            }
            for n in notifications
        ],
    }


@router.post("/{notification_id}/read")
async def mark_as_read(
    notification_id: UUID,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Mark a notification as read."""
    query = select(Notification).where(
        Notification.id == notification_id,
        Notification.user_id == UUID(user_id),
    )
    result = await db.execute(query)
    notification = result.scalar_one_or_none()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.read = True
    notification.read_at = datetime.utcnow()
    await db.commit()
    
    return {"success": True}


@router.post("/read-all")
async def mark_all_as_read(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Mark all notifications as read."""
    query = select(Notification).where(
        Notification.user_id == UUID(user_id),
        Notification.read == False,
    )
    result = await db.execute(query)
    notifications = result.scalars().all()
    
    for n in notifications:
        n.read = True
        n.read_at = datetime.utcnow()
    
    await db.commit()
    
    return {"success": True, "marked_read": len(notifications)}


@router.get("/unread-count")
async def get_unread_count(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Get count of unread notifications."""
    query = select(Notification).where(
        Notification.user_id == UUID(user_id),
        Notification.read == False,
    )
    result = await db.execute(query)
    notifications = result.scalars().all()
    
    return {"unread_count": len(notifications)}


# Helper function to send notifications (called from other services)
async def send_notification(
    db: AsyncSession,
    user_id: UUID,
    notification_type: str,
    title: str,
    message: str,
    data: Optional[dict] = None,
):
    """Create and store a notification."""
    notification = Notification(
        user_id=user_id,
        notification_type=notification_type,
        title=title,
        message=message,
        data=str(data) if data else None,
    )
    db.add(notification)
    await db.commit()
    
    # In production, also push to FCM/APNs here
    return notification
