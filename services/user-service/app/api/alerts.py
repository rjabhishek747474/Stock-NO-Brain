"""
Price Alerts API - New Feature
Set price alerts for stocks
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from uuid import uuid4
from enum import Enum

from app.api.deps import get_current_user_id

router = APIRouter(prefix="/alerts", tags=["alerts"])


class AlertType(str, Enum):
    PRICE_ABOVE = "price_above"
    PRICE_BELOW = "price_below"
    PERCENT_CHANGE_UP = "percent_change_up"
    PERCENT_CHANGE_DOWN = "percent_change_down"


class AlertStatus(str, Enum):
    ACTIVE = "active"
    TRIGGERED = "triggered"
    CANCELLED = "cancelled"


class AlertCreate(BaseModel):
    symbol: str
    alert_type: AlertType
    target_value: float
    note: Optional[str] = None


class AlertResponse(BaseModel):
    id: str
    symbol: str
    alert_type: AlertType
    target_value: float
    status: AlertStatus
    note: Optional[str]
    created_at: datetime
    triggered_at: Optional[datetime]


# In-memory storage
alerts_db: dict = {}


@router.get("")
async def list_alerts(
    status: Optional[AlertStatus] = None,
    user_id: str = Depends(get_current_user_id)
):
    """List all user alerts."""
    user_alerts = [
        a for a in alerts_db.values()
        if a["user_id"] == user_id
    ]
    
    if status:
        user_alerts = [a for a in user_alerts if a["status"] == status]
    
    return {"alerts": user_alerts}


@router.post("")
async def create_alert(
    data: AlertCreate,
    user_id: str = Depends(get_current_user_id)
):
    """Create a new price alert."""
    alert_id = str(uuid4())
    
    alert = {
        "id": alert_id,
        "user_id": user_id,
        "symbol": data.symbol.upper(),
        "alert_type": data.alert_type.value,
        "target_value": data.target_value,
        "status": AlertStatus.ACTIVE.value,
        "note": data.note,
        "created_at": datetime.utcnow(),
        "triggered_at": None,
    }
    
    alerts_db[alert_id] = alert
    return alert


@router.get("/{alert_id}")
async def get_alert(
    alert_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Get a specific alert."""
    alert = alerts_db.get(alert_id)
    if not alert or alert["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.delete("/{alert_id}")
async def cancel_alert(
    alert_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Cancel an alert."""
    alert = alerts_db.get(alert_id)
    if not alert or alert["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    if alert["status"] == AlertStatus.ACTIVE.value:
        alert["status"] = AlertStatus.CANCELLED.value
    
    return {"message": "Alert cancelled"}


@router.post("/check")
async def check_alerts():
    """Check all active alerts against current prices (called by scheduler)."""
    triggered = []
    
    for alert_id, alert in alerts_db.items():
        if alert["status"] != AlertStatus.ACTIVE.value:
            continue
        
        # In production: fetch current price and compare
        # This is a placeholder for the alert checking logic
        # Would be called by a background scheduler
        
    return {"checked": len(alerts_db), "triggered": len(triggered)}
