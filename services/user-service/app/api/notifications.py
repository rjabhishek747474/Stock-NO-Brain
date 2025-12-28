"""
Notification Service API - New Feature
In-app notifications for alerts, news, and events
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from uuid import uuid4
from enum import Enum

from app.api.deps import get_current_user_id

router = APIRouter(prefix="/notifications", tags=["notifications"])


class NotificationType(str, Enum):
    ALERT_TRIGGERED = "alert_triggered"
    PRICE_TARGET_HIT = "price_target_hit"
    EARNINGS_UPCOMING = "earnings_upcoming"
    THESIS_UPDATE = "thesis_update"
    LEARNING_COMPLETE = "learning_complete"
    TRADE_EXECUTED = "trade_executed"
    SYSTEM = "system"


class NotificationResponse(BaseModel):
    id: str
    type: NotificationType
    title: str
    message: str
    is_read: bool
    data: Optional[dict]
    created_at: datetime


# In-memory storage
notifications_db: dict = {}


def create_notification(
    user_id: str,
    notification_type: NotificationType,
    title: str,
    message: str,
    data: Optional[dict] = None
):
    """Create a new notification."""
    notification_id = str(uuid4())
    
    notification = {
        "id": notification_id,
        "user_id": user_id,
        "type": notification_type.value,
        "title": title,
        "message": message,
        "is_read": False,
        "data": data,
        "created_at": datetime.utcnow(),
    }
    
    if user_id not in notifications_db:
        notifications_db[user_id] = []
    
    notifications_db[user_id].insert(0, notification)
    
    # Keep only last 100 notifications per user
    notifications_db[user_id] = notifications_db[user_id][:100]
    
    return notification


@router.get("")
async def list_notifications(
    unread_only: bool = False,
    limit: int = 20,
    user_id: str = Depends(get_current_user_id)
):
    """List user notifications."""
    user_notifications = notifications_db.get(user_id, [])
    
    if unread_only:
        user_notifications = [n for n in user_notifications if not n["is_read"]]
    
    return {
        "notifications": user_notifications[:limit],
        "unread_count": sum(1 for n in notifications_db.get(user_id, []) if not n["is_read"]),
    }


@router.post("/{notification_id}/read")
async def mark_as_read(
    notification_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Mark a notification as read."""
    user_notifications = notifications_db.get(user_id, [])
    
    for notification in user_notifications:
        if notification["id"] == notification_id:
            notification["is_read"] = True
            return {"message": "Marked as read"}
    
    raise HTTPException(status_code=404, detail="Notification not found")


@router.post("/read-all")
async def mark_all_as_read(
    user_id: str = Depends(get_current_user_id)
):
    """Mark all notifications as read."""
    user_notifications = notifications_db.get(user_id, [])
    
    for notification in user_notifications:
        notification["is_read"] = True
    
    return {"message": "All notifications marked as read"}


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Delete a notification."""
    if user_id not in notifications_db:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notifications_db[user_id] = [
        n for n in notifications_db[user_id]
        if n["id"] != notification_id
    ]
    
    return {"message": "Notification deleted"}
